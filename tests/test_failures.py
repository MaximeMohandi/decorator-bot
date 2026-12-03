import pytest

from decorator_bot.failures import (
    BulkAlreadyRunning, BulkGuard, RenameCause, RenameForbidden, forbidden_cause,
)
from decorator_bot.ports import ElementRef
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore
from tests.fakes import FakeClock, FakeGuildGateway, FakeRandom

BOB = ElementRef(1, "member", 1)
OWNER = ElementRef(1, "member", 2)
GENERAL = ElementRef(1, "text_channel", 3)


def test_owner_is_reported_first_whatever_the_rest():
    assert forbidden_cause(target_is_owner=True, has_permission=False,
                           bot_top_position=1, target_top_position=5) == RenameCause.OWNER


def test_the_bots_own_role_is_reported_as_such():
    assert forbidden_cause(target_is_owner=False, has_permission=True, target_is_own_role=True,
                           bot_top_position=1, target_top_position=1) == RenameCause.OWN_ROLE


def test_missing_permission_beats_hierarchy():
    assert forbidden_cause(target_is_owner=False, has_permission=False,
                           bot_top_position=1, target_top_position=5) == RenameCause.PERMISSION


@pytest.mark.parametrize("bot_top, target_top", [(1, 1), (1, 3)])
def test_bot_role_at_or_below_the_target_is_a_hierarchy_problem(bot_top, target_top):
    assert forbidden_cause(target_is_owner=False, has_permission=True,
                           bot_top_position=bot_top, target_top_position=target_top) \
        == RenameCause.HIERARCHY


def test_bot_role_above_the_target_leaves_the_cause_undetermined():
    assert forbidden_cause(target_is_owner=False, has_permission=True,
                           bot_top_position=4, target_top_position=3) is None


def test_channels_have_no_hierarchy():
    assert forbidden_cause(target_is_owner=False, has_permission=True) is None


def test_each_cause_has_its_own_french_message():
    messages = {str(RenameForbidden(cause)) for cause in RenameCause}
    assert len(messages) == len(RenameCause)
    assert str(RenameForbidden()) not in messages  # undetermined cause: generic message


@pytest.fixture
def service_and_gateway():
    gateway = FakeGuildGateway()
    gateway.names.update({BOB: "Bob", OWNER: "Chef", GENERAL: "general"})
    service = DecorationService(gateway, SqliteDecorationStore(":memory:"),
                                FakeRandom("🎲", "🌟", "🔥"), FakeClock())
    return service, gateway


def test_the_bots_own_role_is_skipped_not_failed(service_and_gateway):
    service, gateway = service_and_gateway
    gateway.fail_rename(BOB, RenameForbidden(RenameCause.OWN_ROLE))

    report = service.decorate_all(1)

    assert report.entries[BOB].status == "skipped"
    assert "rôle du bot" in report.entries[BOB].reason
    assert report.failed == 0


def test_owner_is_skipped_as_impossible_not_failed(service_and_gateway):
    service, gateway = service_and_gateway
    gateway.fail_rename(OWNER, RenameForbidden(RenameCause.OWNER))
    gateway.fail_rename(BOB, RenameForbidden(RenameCause.HIERARCHY))

    report = service.decorate_all(1)

    assert report.entries[OWNER].status == "skipped"
    assert "propriétaire" in report.entries[OWNER].reason
    assert report.entries[BOB].status == "failed"
    assert (report.decorated, report.skipped, report.failed) == (1, 1, 1)


def test_failed_renames_are_logged_with_element_and_reason(service_and_gateway, caplog):
    service, gateway = service_and_gateway
    gateway.fail_rename(BOB, RenameForbidden(RenameCause.HIERARCHY))

    with caplog.at_level("WARNING"):
        service.decorate_all(1)

    assert any("member" in r.getMessage() and str(BOB.id) in r.getMessage()
               and "Rôle du bot" in r.getMessage() for r in caplog.records)


def test_guard_refuses_a_second_run_on_the_same_guild_only():
    guard = BulkGuard()
    with guard.acquire(1):
        with pytest.raises(BulkAlreadyRunning):
            with guard.acquire(1):
                pass
        with guard.acquire(2):  # another server is not affected
            pass


def test_guard_is_released_after_an_error():
    guard = BulkGuard()
    with pytest.raises(ValueError):
        with guard.acquire(1):
            raise ValueError("boom")

    with guard.acquire(1):
        pass


def test_a_timed_out_rename_fails_that_element_and_the_run_continues(service_and_gateway):
    from decorator_bot.failures import RenameTimedOut
    service, gateway = service_and_gateway
    gateway.fail_rename(BOB, RenameTimedOut())

    report = service.decorate_all(1)

    assert report.entries[BOB].status == "failed"
    assert "Délai dépassé" in report.entries[BOB].reason
    assert report.decorated == 2
