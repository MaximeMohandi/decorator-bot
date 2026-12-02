"""The decoration service: all domain behaviour, Discord-agnostic."""
from __future__ import annotations

from dataclasses import dataclass

from decorator_bot.icons import ICONS
from decorator_bot.naming import NAME_TOO_LONG_MESSAGE, build_decorated_name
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

    def decorate(self, ref: ElementRef) -> DecorationResult:
        """Décoration: adds an Icône (Encadrement or Préfixe), never removes text;
        skips with a message if even a Préfixe would exceed the maximum length."""
        original = self._gateway.get_name(ref)
        existing = self._store.get(ref)
        if existing is not None:
            if original == existing.decorated_name:
                return DecorationResult(
                    False, "Déjà décoré : utilisez la Redécoration pour changer l'Icône.")
            self._store.delete(ref)  # renamed by a human: current name is the new Nom original
        icon = self._rng.choice(ICONS)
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
