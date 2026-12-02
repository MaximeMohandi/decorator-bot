"""The decoration service: all domain behaviour, Discord-agnostic."""
from __future__ import annotations

from decorator_bot.icons import ICONS
from decorator_bot.ports import (
    Clock, DecorationRecord, DecorationStore, ElementRef, GuildGateway, RandomSource,
)


class DecorationService:
    def __init__(self, gateway: GuildGateway, store: DecorationStore,
                 rng: RandomSource, clock: Clock):
        self._gateway = gateway
        self._store = store
        self._rng = rng
        self._clock = clock

    def decorate(self, ref: ElementRef) -> None:
        """Décoration as a Préfixe: adds an Icône, never removes text."""
        original = self._gateway.get_name(ref)
        icon = self._rng.choice(ICONS)
        decorated = f"{icon} {original}" if original else icon
        self._gateway.rename(ref, decorated)
        self._store.save(DecorationRecord(ref, original, icon, decorated, self._clock.now()))

    def restore(self, ref: ElementRef) -> None:
        """Restauration: only if the current name is still the decorated name."""
        record = self._store.get(ref)
        if record is None:
            return
        if self._gateway.get_name(ref) == record.decorated_name:
            self._gateway.rename(ref, record.original_name)
        self._store.delete(ref)
