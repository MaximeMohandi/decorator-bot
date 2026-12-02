"""Results of a Redécoration and its hourly limit."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

REDECORATION_INTERVAL = timedelta(hours=1)


@dataclass(frozen=True)
class Redecorated:
    """The Icône was swapped."""


@dataclass(frozen=True)
class RedecorationRefused:
    """Refused: the last decoration is under one hour old; `remaining` is the wait."""

    remaining: timedelta


@dataclass(frozen=True)
class RedecorationImpossible:
    """Nothing was changed: `message` (French) explains why (name too long, never decorated)."""

    message: str
