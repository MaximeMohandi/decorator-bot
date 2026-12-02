"""Ports of the decoration service: the guild gateway and the persistence store."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class ElementRef:
    """Identifies an Élément. kind: member, text_channel, voice_channel, category, role."""

    guild_id: int
    kind: str
    id: int


@dataclass(frozen=True)
class DecorationRecord:
    """What the bot remembers about a decorated Élément (ADR 0001)."""

    ref: ElementRef
    original_name: str | None  # None: member with no nickname
    icons: str  # the Icône(s) added, as a string
    decorated_name: str
    decorated_at: datetime


class GuildGateway(Protocol):
    def list_elements(self, guild_id: int) -> list[ElementRef]:
        """Every Élément of the guild: members, text/voice channels, categories, roles."""

    def get_name(self, ref: ElementRef) -> str | None:
        """Current name (server nickname for a member, None if absent)."""

    def rename(self, ref: ElementRef, name: str | None) -> None:
        """Set the name; None clears a member's nickname."""

    def max_name_length(self, kind: str) -> int: ...


class DecorationStore(Protocol):
    def get(self, ref: ElementRef) -> DecorationRecord | None: ...

    def save(self, record: DecorationRecord) -> None: ...

    def delete(self, ref: ElementRef) -> None: ...


class Clock(Protocol):
    def now(self) -> datetime: ...


class RandomSource(Protocol):
    def choice(self, seq): ...
