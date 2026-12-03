"""Test doubles for the decoration service seam."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from decorator_bot.ports import ElementRef


class FakeGuildGateway:
    """In-memory guild: current names by element, plus a log of renames."""

    def __init__(self, max_length: int = 32, normalize_text_channels: bool = False):
        self._normalize_text_channels = normalize_text_channels
        self.names: dict[ElementRef, str | None] = {}
        self.renames: list[tuple[ElementRef, str | None]] = []
        self._max_length = max_length
        self.failures: dict[ElementRef, Exception] = {}

    def fail_rename(self, ref, error: Exception):
        """Make every rename of `ref` raise `error` (permission, rate limit...)."""
        self.failures[ref] = error

    def list_elements(self, guild_id):
        return [ref for ref in self.names if ref.guild_id == guild_id]

    def get_name(self, ref):
        return self.names[ref]

    def rename(self, ref, name):
        if ref in self.failures:
            raise self.failures[ref]
        self.names[ref] = self.normalize_name(ref.kind, name) if name is not None else None
        self.renames.append((ref, name))

    def normalize_name(self, kind, name):
        """Like Discord for text channels (opt-in): lowercase, spaces become hyphens."""
        if self._normalize_text_channels and kind == "text_channel":
            return name.lower().replace(" ", "-")
        return name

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


class FailingSaveStore:
    """Wraps a real store; `save` raises, to simulate a persistence failure."""

    def __init__(self, inner):
        self._inner = inner

    def get(self, ref):
        return self._inner.get(ref)

    def save(self, record):
        raise OSError("disk full")

    def delete(self, ref):
        self._inner.delete(ref)

    def list_for_guild(self, guild_id):
        return self._inner.list_for_guild(guild_id)

    def count(self):
        return self._inner.count()
