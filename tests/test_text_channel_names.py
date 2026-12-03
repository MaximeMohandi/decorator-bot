"""Discord stores text channel names lowercased with hyphens: the bot must still
recognise a name it set itself (it is not a human rename)."""
import pytest

from decorator_bot.ports import ElementRef
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore
from tests.fakes import FakeClock, FakeGuildGateway, FakeRandom

CHAN = ElementRef(1, "text_channel", 7)


@pytest.fixture
def gateway():
    gateway = FakeGuildGateway(max_length=100, normalize_text_channels=True)
    gateway.names[CHAN] = "general"
    return gateway


@pytest.fixture
def clock():
    return FakeClock()


def make_service(gateway, clock, *icons):
    return DecorationService(
        gateway, SqliteDecorationStore(":memory:"), FakeRandom(*icons), clock)


def test_decorated_text_channel_is_restored(gateway, clock):
    service = make_service(gateway, clock, "🎲")
    service.decorate(CHAN)
    assert gateway.names[CHAN] == "🎲-general-🎲"

    result = service.restore(CHAN)

    assert result.restored
    assert gateway.names[CHAN] == "general"


def test_decorating_twice_is_refused_as_already_decorated(gateway, clock):
    service = make_service(gateway, clock, "🎲")
    service.decorate(CHAN)

    assert not service.decorate(CHAN).decorated
    assert gateway.names[CHAN] == "🎲-general-🎲"


def test_redecoration_after_an_hour_swaps_the_icon(gateway, clock):
    service = make_service(gateway, clock, "🎲", "🍀")
    service.decorate(CHAN)
    clock.advance(hours=1)

    service.redecorate(CHAN)

    assert gateway.names[CHAN] == "🍀-general-🍀"
