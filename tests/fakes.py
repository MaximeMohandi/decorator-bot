"""Test doubles for the decoration service seam."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from decorator_bot.ports import ElementRef


class FakeGuildGateway:
    """In-memory guild: current names by element, plus a log of renames."""

    def __init__(self, max_length: int = 32):
        self.names: dict[ElementRef, str | None] = {}
        self.renames: list[tuple[ElementRef, str | None]] = []
        self._max_length = max_length

    def get_name(self, ref):
        return self.names[ref]

    def rename(self, ref, name):
        self.names[ref] = name
        self.renames.append((ref, name))

    def max_name_length(self, kind):
        return self._max_length


class FakeRandom:
    """Returns icons from a scripted list, in order."""

    def __init__(self, *choices: str):
        self._choices = list(choices)

    def choice(self, seq):
        icon = self._choices.pop(0)
        assert icon in seq
        return icon


class FakeClock:
    def __init__(self):
        self._now = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def now(self):
        return self._now

    def advance(self, **kw):
        self._now += timedelta(**kw)
