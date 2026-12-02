"""Per-Élément report of Décorer tout and restore all."""
from __future__ import annotations

from dataclasses import dataclass, field

from decorator_bot.ports import ElementRef

DECORATED = "decorated"
RESTORED = "restored"
SKIPPED = "skipped"
FAILED = "failed"


@dataclass(frozen=True)
class ElementOutcome:
    """status: decorated / restored / skipped / failed; reason explains skipped and failed."""

    status: str
    reason: str = ""


@dataclass
class BulkReport:
    entries: dict[ElementRef, ElementOutcome] = field(default_factory=dict)

    def _count(self, status: str) -> int:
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
