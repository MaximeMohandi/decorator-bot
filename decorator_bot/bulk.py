"""Per-Élément report of Décorer tout and restore all."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from decorator_bot.ports import ElementRef



class BulkStatus(str, Enum):
    DECORATED = "decorated"
    RESTORED = "restored"
    SKIPPED = "skipped"
    FAILED = "failed"


DECORATED = BulkStatus.DECORATED
RESTORED = BulkStatus.RESTORED
SKIPPED = BulkStatus.SKIPPED
FAILED = BulkStatus.FAILED


@dataclass(frozen=True)
class ElementOutcome:
    """status: see BulkStatus; reason explains skipped and failed."""

    status: BulkStatus
    reason: str = ""


@dataclass
class BulkReport:
    entries: dict[ElementRef, ElementOutcome] = field(default_factory=dict)
    purged: int = 0  # records of Éléments deleted from the server, dropped silently

    def _count(self, status: BulkStatus) -> int:
        return sum(1 for e in self.entries.values() if e.status == status)

    @property
    def decorated(self) -> int:
        return self._count(DECORATED)

    @property
    def restored(self) -> int:
        return self._count(RESTORED)

    @property
    def skipped(self) -> int:
        return self._count(SKIPPED)

    @property
    def failed(self) -> int:
        return self._count(FAILED)
