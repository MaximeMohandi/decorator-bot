"""Why a rename can fail, and the guard against concurrent bulk runs. No Discord dependency."""
from __future__ import annotations

from contextlib import contextmanager
from enum import Enum


class RenameCause(str, Enum):
    OWNER = "owner"
    OWN_ROLE = "own_role"
    PERMISSION = "permission"
    HIERARCHY = "hierarchy"
    TIMEOUT = "timeout"


RENAME_FORBIDDEN_MESSAGE = (
    "Le bot n'a pas le droit de renommer cet élément : permission « Gérer les rôles / "
    "salons / pseudos » manquante, rôle du bot placé sous celui du membre ou du rôle visé, "
    "ou propriétaire du serveur."
)

CAUSE_MESSAGES = {
    RenameCause.OWNER:
        "Impossible : Discord interdit à un bot de renommer le propriétaire du serveur.",
    RenameCause.OWN_ROLE:
        "Ignoré : c'est le rôle du bot lui-même, il ne peut pas le renommer.",
    RenameCause.PERMISSION:
        "Permission manquante : le bot a besoin de « Gérer les rôles / salons / pseudos » "
        "pour cet élément.",
    RenameCause.HIERARCHY:
        "Rôle du bot trop bas : il doit être placé au-dessus du rôle de l'élément "
        "(une égalité ne suffit pas).",
    RenameCause.TIMEOUT:
        "Délai dépassé : Discord n'a pas répondu à temps (limite de débit probable).",
}

ALREADY_RUNNING_MESSAGE = "Un traitement de masse est déjà en cours sur ce serveur."


class RenameForbidden(Exception):
    """The bot is not allowed to rename an Élément; `cause` is None when undetermined."""

    def __init__(self, cause: RenameCause | None = None):
        self.cause = cause
        super().__init__(CAUSE_MESSAGES[cause] if cause else RENAME_FORBIDDEN_MESSAGE)


class RenameTimedOut(RenameForbidden):
    """Discord did not answer a rename in time; the run goes on with the next Élément."""

    def __init__(self):
        super().__init__(RenameCause.TIMEOUT)


# Causes nobody can fix: bulk runs report them as skipped, not failed.
UNFIXABLE_CAUSES = (RenameCause.OWNER, RenameCause.OWN_ROLE)


def forbidden_cause(*, target_is_owner: bool, has_permission: bool,
                    target_is_own_role: bool = False,
                    bot_top_position: int | None = None,
                    target_top_position: int | None = None) -> RenameCause | None:
    """Best guess of why Discord answered 403 (None if none of the known causes applies).

    Positions only matter for Éléments ranked by role (members, roles); an equal position
    is refused by Discord, as is a lower one."""
    if target_is_owner:
        return RenameCause.OWNER
    if target_is_own_role:
        return RenameCause.OWN_ROLE
    if not has_permission:
        return RenameCause.PERMISSION
    if (bot_top_position is not None and target_top_position is not None
            and bot_top_position <= target_top_position):
        return RenameCause.HIERARCHY
    return None


class BulkAlreadyRunning(Exception):
    def __init__(self):
        super().__init__(ALREADY_RUNNING_MESSAGE)


class BulkGuard:
    """At most one bulk run per server at a time (used from the single event loop)."""

    def __init__(self):
        self._running: set[int] = set()

    @contextmanager
    def acquire(self, guild_id: int):
        if guild_id in self._running:
            raise BulkAlreadyRunning()
        self._running.add(guild_id)
        try:
            yield
        finally:
            self._running.discard(guild_id)
