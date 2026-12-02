"""French messages for command answers. Plain functions, no Discord dependency."""
from __future__ import annotations

import math
from datetime import timedelta

from decorator_bot.bulk import FAILED, SKIPPED, BulkReport
from decorator_bot.ports import ElementRef
from decorator_bot.redecoration import Redecorated, RedecorationImpossible, RedecorationRefused
from decorator_bot.service import DecorationResult, RestorationResult

DISCORD_MESSAGE_LIMIT = 2000
MAX_LISTED_PER_STATUS = 10

RENAME_FORBIDDEN_MESSAGE = (
    "Le bot n'a pas le droit de renommer cet élément : permission « Gérer les rôles / "
    "salons / pseudos » manquante, rôle du bot placé sous celui du membre ou du rôle visé, "
    "ou propriétaire du serveur."
)
PERMISSION_REFUSED_MESSAGE = (
    "Cette commande est réservée aux membres ayant la permission « Gérer le serveur »."
)


class RenameForbidden(Exception):
    """The bot is not allowed to rename an Élément (permission, role hierarchy, owner)."""

    def __init__(self):
        super().__init__(RENAME_FORBIDDEN_MESSAGE)


def mention(ref: ElementRef) -> str:
    if ref.kind == "member":
        return f"<@{ref.id}>"
    if ref.kind == "role":
        return f"<@&{ref.id}>"
    return f"<#{ref.id}>"


def format_wait(remaining: timedelta) -> str:
    minutes = max(1, math.ceil(remaining.total_seconds() / 60))
    return f"{minutes} minute" + ("s" if minutes > 1 else "")


def decoration_message(result: DecorationResult) -> str:
    return "Élément décoré !" if result.decorated else result.message


def restoration_message(result: RestorationResult) -> str:
    return "Élément restauré à son nom original." if result.restored else result.message


def redecoration_message(
        outcome: Redecorated | RedecorationRefused | RedecorationImpossible) -> str:
    if isinstance(outcome, RedecorationImpossible):
        return outcome.message
    if isinstance(outcome, RedecorationRefused):
        return ("Redécoration limitée à une fois par heure : "
                f"réessayez dans {format_wait(outcome.remaining)}.")
    return "Élément redécoré avec une nouvelle icône !"


def _problem_lines(report: BulkReport, status: str, title: str) -> list[str]:
    items = [(ref, o) for ref, o in report.entries.items() if o.status == status]
    if not items:
        return []
    lines = [f"{title} :"]
    lines += [f"- {mention(ref)} : {o.reason}" for ref, o in items[:MAX_LISTED_PER_STATUS]]
    if len(items) > MAX_LISTED_PER_STATUS:
        lines.append(f"- … et {len(items) - MAX_LISTED_PER_STATUS} autres")
    return lines


def _summary(headline: str, report: BulkReport) -> str:
    lines = [headline]
    lines += _problem_lines(report, SKIPPED, "Ignorés")
    lines += _problem_lines(report, FAILED, "Échecs")
    text = "\n".join(lines)
    if len(text) > DISCORD_MESSAGE_LIMIT:
        text = text[:DISCORD_MESSAGE_LIMIT - 1] + "…"
    return text


def decorate_all_message(report: BulkReport) -> str:
    return _summary(
        f"Décorer tout terminé : {report.decorated} décoré(s), "
        f"{report.skipped} ignoré(s), {report.failed} échec(s).", report)


def restore_all_message(report: BulkReport) -> str:
    return _summary(
        f"Restauration terminée : {report.restored} restauré(s), "
        f"{report.skipped} ignoré(s), {report.failed} échec(s).", report)
