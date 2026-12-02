from datetime import timedelta

from decorator_bot.bulk import (
    DECORATED, FAILED, RESTORED, SKIPPED, BulkReport, ElementOutcome,
)
from decorator_bot.messages import (
    decorate_all_message, decoration_message, redecoration_message,
    restoration_message, restore_all_message,
)
from decorator_bot.ports import ElementRef
from decorator_bot.redecoration import Redecorated, RedecorationRefused
from decorator_bot.service import DecorationResult, RestorationResult


def test_refused_redecoration_tells_remaining_wait_in_minutes():
    msg = redecoration_message(RedecorationRefused(timedelta(minutes=42)))
    assert "42 minutes" in msg


def test_remaining_wait_rounds_up_and_is_singular_at_one_minute():
    assert "1 minute." in redecoration_message(RedecorationRefused(timedelta(seconds=20)))
    assert "13 minutes" in redecoration_message(
        RedecorationRefused(timedelta(minutes=12, seconds=1)))


def test_redecoration_success():
    assert "redécoré" in redecoration_message(Redecorated()).lower()


def test_decoration_and_restoration_messages():
    assert "décoré" in decoration_message(DecorationResult(True)).lower()
    assert decoration_message(DecorationResult(False, "Déjà décoré.")) == "Déjà décoré."
    assert "restauré" in restoration_message(RestorationResult(True)).lower()
    assert restoration_message(RestorationResult(False, "Non décoré par le bot.")) \
        == "Non décoré par le bot."


def _report():
    report = BulkReport()
    report.entries[ElementRef(1, "member", 10)] = ElementOutcome(DECORATED)
    report.entries[ElementRef(1, "role", 11)] = ElementOutcome(DECORATED)
    report.entries[ElementRef(1, "text_channel", 12)] = ElementOutcome(SKIPPED, "Déjà décoré")
    report.entries[ElementRef(1, "category", 13)] = ElementOutcome(FAILED, "Permission manquante")
    return report


def test_decorate_all_summary_has_counts_and_lists_problems_with_mentions():
    msg = decorate_all_message(_report())
    assert "2 décoré" in msg and "1 ignoré" in msg and "1 échec" in msg
    assert "<#12> : Déjà décoré" in msg
    assert "<#13> : Permission manquante" in msg


def test_restore_all_summary_counts_restored():
    report = BulkReport()
    report.entries[ElementRef(1, "member", 10)] = ElementOutcome(RESTORED)
    report.entries[ElementRef(1, "role", 11)] = ElementOutcome(SKIPPED, "Renommé")
    msg = restore_all_message(report)
    assert "1 restauré" in msg and "1 ignoré" in msg and "<@&11> : Renommé" in msg
    assert "<@10>" not in msg


def test_summary_stays_under_discord_limit_with_many_problems():
    report = BulkReport()
    for i in range(500):
        report.entries[ElementRef(1, "member", i)] = ElementOutcome(FAILED, "Permission manquante")
    msg = decorate_all_message(report)
    assert len(msg) <= 2000
    assert "500 échec" in msg and "autres" in msg
