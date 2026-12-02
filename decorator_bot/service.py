"""The decoration service: all domain behaviour, Discord-agnostic."""
from __future__ import annotations

from dataclasses import dataclass

from decorator_bot.bulk import (
    DECORATED, FAILED, RESTORED, SKIPPED, BulkReport, ElementOutcome,
)
from decorator_bot.icons import ICONS
from decorator_bot.naming import NAME_TOO_LONG_MESSAGE, build_decorated_name
from decorator_bot.redecoration import (
    REDECORATION_INTERVAL, Redecorated, RedecorationImpossible, RedecorationRefused,
)
from decorator_bot.ports import (
    Clock, DecorationRecord, DecorationStore, ElementRef, GuildGateway, RandomSource,
)


@dataclass(frozen=True)
class DecorationResult:
    decorated: bool
    message: str = ""


@dataclass(frozen=True)
class RestorationResult:
    restored: bool
    message: str = ""


NEVER_DECORATED_MESSAGE = "Pas encore décoré : utilisez d'abord /décorer."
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
            if original == existing.decorated_name:
                return DecorationResult(
                    False, "Déjà décoré : utilisez la Redécoration pour changer l'Icône.")
            self._store.delete(ref)  # renamed by a human: current name is the new Nom original
        return self._decorate_as(ref, original, _exclude_icon)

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
            return RestorationResult(False, "Non décoré par le bot.")
        if self._gateway.get_name(ref) != record.decorated_name:
            self._store.delete(ref)
            return RestorationResult(False, RENAMED_BY_HUMAN_MESSAGE)
        self._gateway.rename(ref, record.original_name)
        self._store.delete(ref)
        return RestorationResult(True)

    def decorate_all(self, guild_id: int) -> BulkReport:
        """Décorer tout: decorates every undecorated Élément; one failure never stops the run."""
        report = BulkReport()
        for ref in self._gateway.list_elements(guild_id):
            try:
                result = self.decorate(ref)
            except Exception as error:  # permission, rate limit...
                report.entries[ref] = ElementOutcome(FAILED, str(error) or type(error).__name__)
                continue
            report.entries[ref] = (ElementOutcome(DECORATED) if result.decorated
                                   else ElementOutcome(SKIPPED, result.message))
        return report

    def restore_all(self, guild_id: int) -> BulkReport:
        """Restores every Élément the bot decorated; Éléments never decorated are not reported."""
        report = BulkReport()
        for ref in self._gateway.list_elements(guild_id):
            if self._store.get(ref) is None:
                continue
            try:
                result = self.restore(ref)
            except Exception as error:
                report.entries[ref] = ElementOutcome(FAILED, str(error) or type(error).__name__)
                continue
            report.entries[ref] = (ElementOutcome(RESTORED) if result.restored
                                   else ElementOutcome(SKIPPED, result.message))
        return report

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
        if current == record.decorated_name:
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
