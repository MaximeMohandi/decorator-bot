"""Ports of the decoration service: the guild gateway and the persistence store."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Protocol


class ElementKind(str, Enum):
    """Kinds of Élément; the values are what SQLite stores."""

    MEMBER = "member"
    TEXT_CHANNEL = "text_channel"
    VOICE_CHANNEL = "voice_channel"
    CATEGORY = "category"
    ROLE = "role"


@dataclass(frozen=True)
class ElementRef:
    """Identifies an Élément."""

    guild_id: int
    kind: ElementKind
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

    def max_name_length(self, kind: ElementKind) -> int: ...

    def normalize_name(self, kind: ElementKind, name: str) -> str:
        """The name Discord will actually store for `name` (text channels: lowercase,
        spaces become hyphens). Used to compare a recorded name with the current one."""


class DecorationStore(Protocol):
    def get(self, ref: ElementRef) -> DecorationRecord | None: ...

    def save(self, record: DecorationRecord) -> None: ...

    def delete(self, ref: ElementRef) -> None: ...

    def list_for_guild(self, guild_id: int) -> list[DecorationRecord]: ...

    def count(self) -> int: ...


class Clock(Protocol):
    def now(self) -> datetime: ...


class RandomSource(Protocol):
    def choice(self, seq): ...
