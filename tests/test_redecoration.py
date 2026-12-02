from datetime import timedelta

import pytest

from decorator_bot.icons import ICONS
from decorator_bot.ports import ElementRef
from decorator_bot.naming import NAME_TOO_LONG_MESSAGE
from decorator_bot.redecoration import Redecorated, RedecorationImpossible, RedecorationRefused
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore
from tests.fakes import FakeClock, FakeGuildGateway, FakeRandom

BOB = ElementRef(guild_id=1, kind="member", id=42)


@pytest.fixture
def gateway():
    return FakeGuildGateway()


@pytest.fixture
def store():
    return SqliteDecorationStore(":memory:")


@pytest.fixture
def clock():
    return FakeClock()


def make_service(gateway, store, clock, *icons):
    return DecorationService(gateway, store, FakeRandom(*icons), clock)


def test_redecoration_swaps_the_icone_keeping_the_nom_original(gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    clock.advance(hours=2)

    result = service.redecorate(BOB)

    assert result == Redecorated()
    assert gateway.names[BOB] == "🌟 Bob 🌟"
    assert store.get(BOB).original_name == "Bob"


def test_redecoration_never_offers_the_current_icone(gateway, store, clock):
    class RecordingRandom:
        def __init__(self):
            self.seen = []
            self._icons = iter(["🎲", "🌟"])

        def choice(self, seq):
            self.seen.append(list(seq))
            return next(self._icons)

    rng = RecordingRandom()
    gateway.names[BOB] = "Bob"
    service = DecorationService(gateway, store, rng, clock)
    service.decorate(BOB)
    clock.advance(hours=1)

    service.redecorate(BOB)

    assert set(rng.seen[-1]) == set(ICONS) - {"🎲"}


def test_redecoration_refused_under_one_hour_reports_remaining_wait(gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    clock.advance(minutes=45)

    result = service.redecorate(BOB)

    assert result == RedecorationRefused(remaining=timedelta(minutes=15))
    assert gateway.names[BOB] == "🎲 Bob 🎲"


def test_redecoration_allowed_at_exactly_one_hour(gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    clock.advance(hours=1)

    assert service.redecorate(BOB) == Redecorated()


def test_redecoration_restarts_the_hourly_limit(gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    clock.advance(hours=1)
    service.redecorate(BOB)
    clock.advance(minutes=10)

    assert service.redecorate(BOB) == RedecorationRefused(remaining=timedelta(minutes=50))


def test_human_rename_becomes_the_new_nom_original_on_redecoration(gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    gateway.names[BOB] = "Robert"
    clock.advance(hours=2)

    service.redecorate(BOB)

    assert gateway.names[BOB] == "🌟 Robert 🌟"
    assert store.get(BOB).original_name == "Robert"


def test_member_without_nickname_is_redecorated_and_still_restorable(gateway, store, clock):
    gateway.names[BOB] = None
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    clock.advance(hours=2)

    service.redecorate(BOB)
    assert gateway.names[BOB] == "🌟"
    service.restore(BOB)

    assert gateway.names[BOB] is None


def test_redecoration_that_cannot_fit_is_reported_and_changes_nothing(gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    gateway.max_name_length = lambda kind: 4  # not even a Préfixe ("🌟 Bob") fits
    clock.advance(hours=2)

    result = service.redecorate(BOB)

    assert isinstance(result, RedecorationImpossible)
    assert result.message == NAME_TOO_LONG_MESSAGE
    assert gateway.names[BOB] == "🎲 Bob 🎲"
    assert store.get(BOB).original_name == "Bob"


def test_redecoration_whose_rename_fails_keeps_the_record_and_the_decoration(
        gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    clock.advance(hours=2)
    gateway.fail_rename(BOB, PermissionError("Missing Permissions"))

    with pytest.raises(PermissionError):
        service.redecorate(BOB)

    assert gateway.names[BOB] == "🎲 Bob 🎲"
    record = store.get(BOB)
    assert record.original_name == "Bob" and record.icons == "🎲"


def test_human_renamed_element_is_not_blocked_by_the_hourly_limit(gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲", "🌟")
    service.decorate(BOB)
    gateway.names[BOB] = "Robert"
    clock.advance(minutes=5)

    assert service.redecorate(BOB) == Redecorated()
    assert gateway.names[BOB] == "🌟 Robert 🌟"
    assert store.get(BOB).original_name == "Robert"


def test_redecorating_an_element_never_decorated_points_to_the_decorate_command(
        gateway, store, clock):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, clock, "🎲")

    result = service.redecorate(BOB)

    assert isinstance(result, RedecorationImpossible)
    assert "/décorer" in result.message
    assert gateway.names[BOB] == "Bob"
    assert store.get(BOB) is None
