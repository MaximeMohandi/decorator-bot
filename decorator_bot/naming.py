"""Building a decorated name: Encadrement, falling back to Préfixe, never truncating."""
from __future__ import annotations

NAME_TOO_LONG_MESSAGE = "Nom trop long : même un Préfixe dépasserait la longueur maximale."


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
