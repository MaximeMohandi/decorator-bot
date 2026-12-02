import pytest

from decorator_bot.ports import ElementRef
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore
from tests.fakes import FakeClock, FakeGuildGateway, FakeRandom

BOB = ElementRef(1, "member", 1)
GENERAL = ElementRef(1, "text_channel", 2)
ADMIN = ElementRef(1, "role", 3)


@pytest.fixture
def gateway():
    return FakeGuildGateway()


@pytest.fixture
def store():
    return SqliteDecorationStore(":memory:")


def make_service(gateway, store, *icons):
    return DecorationService(gateway, store, FakeRandom(*icons), FakeClock())


def test_decorer_tout_decorates_every_undecorated_element(gateway, store):
    gateway.names.update({BOB: "Bob", GENERAL: "general", ADMIN: "Admin"})
    service = make_service(gateway, store, "🎲", "🌟", "🔥")

    report = service.decorate_all(1)

    assert gateway.names[BOB] == "🎲 Bob 🎲"
    assert gateway.names[GENERAL] == "🌟 general 🌟"
    assert gateway.names[ADMIN] == "🔥 Admin 🔥"
    assert report.decorated == 3 and report.skipped == 0 and report.failed == 0


def test_decorer_tout_skips_already_decorated_elements(gateway, store):
    gateway.names.update({BOB: "Bob", GENERAL: "general"})
    service = make_service(gateway, store, "🎲", "🌟")
    service.decorate(BOB)

    report = service.decorate_all(1)

    assert gateway.names[BOB] == "🎲 Bob 🎲"
    assert gateway.names[GENERAL] == "🌟 general 🌟"
    assert (report.decorated, report.skipped, report.failed) == (1, 1, 0)
    assert report.entries[BOB].status == "skipped"
    assert "Redécoration" in report.entries[BOB].reason


def test_decorer_tout_continues_after_a_failure_and_reports_the_reason(gateway, store):
    gateway.names.update({BOB: "Bob", GENERAL: "general", ADMIN: "Admin"})
    gateway.fail_rename(GENERAL, PermissionError("Missing Permissions"))
    service = make_service(gateway, store, "🎲", "🌟", "🔥")

    report = service.decorate_all(1)

    assert gateway.names[BOB] == "🎲 Bob 🎲"
    assert gateway.names[ADMIN] != "Admin"
    assert gateway.names[GENERAL] == "general"
    assert store.get(GENERAL) is None
    assert (report.decorated, report.skipped, report.failed) == (2, 0, 1)
    assert report.entries[GENERAL].status == "failed"
    assert "Missing Permissions" in report.entries[GENERAL].reason


def test_decorer_tout_reports_a_too_long_name_as_skipped(gateway, store):
    gateway.names.update({BOB: "Bob", GENERAL: "x" * 32})
    service = make_service(gateway, store, "🎲", "🌟")

    report = service.decorate_all(1)

    assert report.entries[GENERAL].status == "skipped"
    assert report.entries[BOB].status == "decorated"


def test_restore_all_restores_decorated_and_reports_human_renames_as_skipped(gateway, store):
    gateway.names.update({BOB: "Bob", GENERAL: "general", ADMIN: "Admin"})
    service = make_service(gateway, store, "🎲", "🌟")
    service.decorate(BOB)
    service.decorate(GENERAL)
    gateway.names[GENERAL] = "salon"  # renamed by a human

    report = service.restore_all(1)

    assert gateway.names[BOB] == "Bob"
    assert gateway.names[GENERAL] == "salon"
    assert gateway.names[ADMIN] == "Admin"
    assert report.entries[BOB].status == "restored"
    assert report.entries[GENERAL].status == "skipped"
    assert ADMIN not in report.entries
    assert (report.restored, report.skipped, report.failed) == (1, 1, 0)


def test_restore_all_continues_after_a_failure(gateway, store):
    gateway.names.update({BOB: "Bob", GENERAL: "general"})
    service = make_service(gateway, store, "🎲", "🌟")
    service.decorate(BOB)
    service.decorate(GENERAL)
    gateway.fail_rename(BOB, PermissionError("Missing Permissions"))

    report = service.restore_all(1)

    assert gateway.names[GENERAL] == "general"
    assert (report.restored, report.skipped, report.failed) == (1, 0, 1)
    assert report.entries[BOB].status == "failed"
    assert store.get(BOB) is not None  # still restorable later


def test_bulk_report_carries_the_french_rename_forbidden_message(gateway, store):
    from decorator_bot.messages import RENAME_FORBIDDEN_MESSAGE, RenameForbidden
    gateway.names.update({BOB: "Bob"})
    gateway.fail_rename(BOB, RenameForbidden())

    report = make_service(gateway, store, "🎲").decorate_all(1)

    assert report.entries[BOB].reason == RENAME_FORBIDDEN_MESSAGE
