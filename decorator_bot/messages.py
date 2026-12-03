"""French messages for command answers. Plain functions, no Discord dependency."""
from __future__ import annotations

import math
from datetime import timedelta

from decorator_bot.bulk import FAILED, SKIPPED, BulkReport
from decorator_bot.failures import RENAME_FORBIDDEN_MESSAGE, RenameForbidden  # noqa: F401 (re-exported)
from decorator_bot.ports import ElementRef
from decorator_bot.redecoration import Redecorated, RedecorationImpossible, RedecorationRefused
from decorator_bot.service import DecorationResult, RestorationResult

DISCORD_MESSAGE_LIMIT = 2000
MAX_LISTED_PER_GROUP = 10

PERMISSION_REFUSED_MESSAGE = (
    "Cette commande est réservée aux membres ayant la permission « Gérer le serveur »."
)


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


def _cause_groups(report: BulkReport, status: str, title: str) -> list[str]:
    """One line per cause: the reason, how many Éléments, and their mentions."""
    groups: dict[str, list[ElementRef]] = {}
    for ref, outcome in report.entries.items():
        if outcome.status == status:
            groups.setdefault(outcome.reason, []).append(ref)
    if not groups:
        return []
    lines = [f"{title} :"]
    for reason, refs in groups.items():
        shown = refs[:MAX_LISTED_PER_GROUP]
        line = f"- {reason} ({len(refs)}) : " + ", ".join(mention(r) for r in shown)
        if len(refs) > len(shown):
            line += f" … et {len(refs) - len(shown)} autres"
        lines.append(line)
    return lines


def _purged_line(report: BulkReport) -> list[str]:
    if not report.purged:
        return []
    noun = "élément disparu purgé" if report.purged == 1 else "éléments disparus purgés"
    return [f"{report.purged} {noun} (supprimés du serveur)."]


def _summary(headline: str, report: BulkReport) -> str:
    lines = [headline] + _purged_line(report)
    lines += _cause_groups(report, SKIPPED, "Ignorés")
    lines += _cause_groups(report, FAILED, "Échecs")
    text = lines[0]
    for index, line in enumerate(lines[1:], start=1):
        if len(text) + len(line) + 1 > DISCORD_MESSAGE_LIMIT - 40:
            return text + f"\n… et {len(lines) - index} lignes non affichées."
        text += "\n" + line
    return text


def decorate_all_message(report: BulkReport) -> str:
    return _summary(
        f"Décorer tout terminé : {report.decorated} décoré(s), "
        f"{report.skipped} ignoré(s), {report.failed} échec(s).", report)


def restore_all_message(report: BulkReport) -> str:
    return _summary(
        f"Restauration terminée : {report.restored} restauré(s), "
        f"{report.skipped} ignoré(s), {report.failed} échec(s).", report)
