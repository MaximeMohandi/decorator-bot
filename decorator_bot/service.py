"""The decoration service: all domain behaviour, Discord-agnostic."""
from __future__ import annotations

from dataclasses import dataclass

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

    def restore(self, ref: ElementRef) -> None:
        """Restauration: only if the current name is still the decorated name."""
        record = self._store.get(ref)
        if record is None:
            return
        if self._gateway.get_name(ref) == record.decorated_name:
            self._gateway.rename(ref, record.original_name)
        self._store.delete(ref)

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
