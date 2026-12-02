"""The decoration service: all domain behaviour, Discord-agnostic."""
from __future__ import annotations

from dataclasses import dataclass

from decorator_bot.bulk import (
    DECORATED, FAILED, RESTORED, SKIPPED, BulkReport, ElementOutcome,
)
from decorator_bot.icons import ICONS
from decorator_bot.naming import NAME_TOO_LONG_MESSAGE, build_decorated_name
from decorator_bot.redecoration import REDECORATION_INTERVAL, Redecorated, RedecorationRefused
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
        icon = self._rng.choice([i for i in ICONS if i != _exclude_icon])
        decorated = build_decorated_name(
            original, icon, self._gateway.max_name_length(ref.kind))
        if decorated is None:
            return DecorationResult(False, NAME_TOO_LONG_MESSAGE)
        self._gateway.rename(ref, decorated)
        self._store.save(DecorationRecord(ref, original, icon, decorated, self._clock.now()))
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

    def redecorate(self, ref: ElementRef) -> Redecorated | RedecorationRefused:
        """Redécoration: restore, then decorate with a different Icône.

        Refused under one hour after the last decoration. A name changed by a
        human is kept: Restauration leaves it alone, so it becomes the new Nom original.
        """
        record = self._store.get(ref)
        if record is not None:
            elapsed = self._clock.now() - record.decorated_at
            if elapsed < REDECORATION_INTERVAL:
                return RedecorationRefused(remaining=REDECORATION_INTERVAL - elapsed)
        self.restore(ref)
        self.decorate(ref, _exclude_icon=record.icons if record else None)
        return Redecorated()
