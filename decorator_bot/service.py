"""The decoration service: all domain behaviour, Discord-agnostic."""
from __future__ import annotations

import logging
from dataclasses import dataclass

from decorator_bot.bulk import (
    DECORATED, FAILED, RESTORED, SKIPPED, BulkReport, ElementOutcome,
)
from decorator_bot.failures import UNFIXABLE_CAUSES, RenameForbidden
from decorator_bot.icons import ICONS
from decorator_bot.naming import NAME_TOO_LONG_MESSAGE, build_decorated_name
from decorator_bot.redecoration import (
    REDECORATION_INTERVAL, Redecorated, RedecorationImpossible, RedecorationRefused,
)
from decorator_bot.ports import (
    Clock, DecorationRecord, DecorationStore, ElementRef, GuildGateway, RandomSource,
)


_log = logging.getLogger(__name__)


@dataclass(frozen=True)
class DecorationResult:
    decorated: bool
    message: str = ""


@dataclass(frozen=True)
class RestorationResult:
    restored: bool
    message: str = ""


NEVER_DECORATED_MESSAGE = "Pas encore décoré : utilisez d'abord /décorer."
NOT_DECORATED_MESSAGE = (
    "Non décoré par le bot. (Si l'élément porte pourtant une icône posée par le bot, "
    "celui-ci utilise peut-être une autre base de données.)")
RENAMED_BY_HUMAN_MESSAGE = "Renommé par un humain : nom laissé tel quel."


class DecorationService:
    def __init__(self, gateway: GuildGateway, store: DecorationStore,
                 rng: RandomSource, clock: Clock):
        self._gateway = gateway
        self._store = store
        self._rng = rng
        self._clock = clock

    def decorate(self, ref: ElementRef, _exclude_icon: str | None = None) -> DecorationResult:
        """Décoration: adds an Icône (Encadrement or Préfixe), never removes text;
        skips with a message if even a Préfixe would exceed the maximum length."""
        original = self._gateway.get_name(ref)
        existing = self._store.get(ref)
        if existing is not None:
            if self._is_still_decorated(existing, original):
                return DecorationResult(
                    False, "Déjà décoré : utilisez la Redécoration pour changer l'Icône.")
            self._store.delete(ref)  # renamed by a human: current name is the new Nom original
        return self._decorate_as(ref, original, _exclude_icon)

    def _is_still_decorated(self, record: DecorationRecord, current: str | None) -> bool:
        """True if `current` is the name the bot set (as Discord stored it, not as sent)."""
        expected = self._gateway.normalize_name(record.ref.kind, record.decorated_name)
        return current == expected

    def _decorate_as(self, ref, original, exclude_icon, previous=None) -> DecorationResult:
        """Save the record first, then rename; undo the record if the rename fails (ADR 0001).

        `previous` is the record to put back on failure (None: leave no record)."""
        icon = self._rng.choice([i for i in ICONS if i != exclude_icon])
        decorated = build_decorated_name(
            original, icon, self._gateway.max_name_length(ref.kind))
        if decorated is None:
            return DecorationResult(False, NAME_TOO_LONG_MESSAGE)
        self._store.save(DecorationRecord(ref, original, icon, decorated, self._clock.now()))
        try:
            self._gateway.rename(ref, decorated)
        except Exception:
            if previous is None:
                self._store.delete(ref)
            else:
                self._store.save(previous)
            raise
        return DecorationResult(True)

    def restore(self, ref: ElementRef) -> RestorationResult:
        """Restauration: only if the current name is still the decorated name."""
        record = self._store.get(ref)
        if record is None:
            return RestorationResult(False, NOT_DECORATED_MESSAGE)
        if not self._is_still_decorated(record, self._gateway.get_name(ref)):
            return RestorationResult(False, RENAMED_BY_HUMAN_MESSAGE)  # record kept: ADR 0002
        self._gateway.rename(ref, record.original_name)
        self._store.delete(ref)
        return RestorationResult(True)

    def _run_bulk(self, guild_id, action, success, succeeded, only_if_recorded=False) -> BulkReport:
        """Apply `action` to every Élément; one failure never stops the run."""
        report = BulkReport()
        for ref in self._gateway.list_elements(guild_id):
            if only_if_recorded and self._store.get(ref) is None:
                continue
            try:
                result = action(ref)
            except Exception as error:  # permission, rate limit, timeout...
                reason = str(error) or type(error).__name__
                _log.warning("Échec sur %s %s : %s", getattr(ref.kind, "value", ref.kind),
                             ref.id, reason)
                # Owner, the bot's own role: nothing anyone can fix, so not a failure.
                unfixable = isinstance(error, RenameForbidden) and error.cause in UNFIXABLE_CAUSES
                report.entries[ref] = ElementOutcome(SKIPPED if unfixable else FAILED, reason)
                continue
            report.entries[ref] = (ElementOutcome(success) if succeeded(result)
                                   else ElementOutcome(SKIPPED, result.message))
        return report

    def decorate_all(self, guild_id: int) -> BulkReport:
        """Décorer tout: decorates every undecorated Élément."""
        return self._run_bulk(guild_id, self.decorate, DECORATED, lambda r: r.decorated)

    def restore_all(self, guild_id: int) -> BulkReport:
        """Restores every Élément the bot decorated; Éléments never decorated are not reported."""
        report = self._run_bulk(guild_id, self.restore, RESTORED, lambda r: r.restored,
                                only_if_recorded=True)
        report.purged = self._purge_vanished(guild_id)
        return report

    def _purge_vanished(self, guild_id: int) -> int:
        """Drop the records of Éléments no longer in the server (ADR 0002)."""
        existing = set(self._gateway.list_elements(guild_id))
        vanished = [r.ref for r in self._store.list_for_guild(guild_id)
                    if r.ref not in existing]
        for ref in vanished:
            self._store.delete(ref)
        return len(vanished)

    def redecorate(self, ref: ElementRef) -> Redecorated | RedecorationRefused | RedecorationImpossible:
        """Redécoration: swap the Icône for a different one, in a single rename.

        Refused under one hour after the last decoration, unless a human renamed the
        Élément since: its current name then becomes the new Nom original. Nothing
        changes if the new name does not fit or the rename fails.
        """
        record = self._store.get(ref)
        if record is None:
            return RedecorationImpossible(NEVER_DECORATED_MESSAGE)
        current = self._gateway.get_name(ref)
        if self._is_still_decorated(record, current):
            elapsed = self._clock.now() - record.decorated_at
            if elapsed < REDECORATION_INTERVAL:
                return RedecorationRefused(remaining=REDECORATION_INTERVAL - elapsed)
            original = record.original_name
        else:
            original = current  # renamed by a human
        result = self._decorate_as(ref, original, record.icons, previous=record)
        if not result.decorated:
            return RedecorationImpossible(result.message)
        return Redecorated()
