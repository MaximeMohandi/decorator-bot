"""Building a decorated name: Encadrement, falling back to Préfixe, never truncating."""
from __future__ import annotations

from dataclasses import dataclass

NAME_TOO_LONG = "name_too_long"


@dataclass(frozen=True)
class DecorateResult:
    """Outcome of decorate: decorated, or skipped with a reason."""

    decorated: bool
    skip_reason: str | None = None


def build_decorated_name(original: str | None, icon: str, max_length: int) -> str | None:
    """Encadrement if it fits, else Préfixe, else None (does not fit, never truncated)."""
    if not original:  # member with no nickname: nothing to frame
        candidates = [icon]
    else:
        candidates = [f"{icon} {original} {icon}", f"{icon} {original}"]
    for name in candidates:
        if len(name) <= max_length:
            return name
    return None
