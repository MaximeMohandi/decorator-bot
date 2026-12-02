import pytest

from decorator_bot.ports import ElementRef
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore
from tests.fakes import FakeClock, FakeGuildGateway, FakeRandom

KINDS = ["member", "text_channel", "voice_channel", "category", "role"]


@pytest.fixture
def gateway():
    return FakeGuildGateway()


@pytest.fixture
def store():
    return SqliteDecorationStore(":memory:")


def make_service(gateway, store, *icons):
    return DecorationService(gateway, store, FakeRandom(*icons), FakeClock())


@pytest.mark.parametrize("kind", KINDS)
def test_each_kind_can_be_decorated_and_restored(gateway, store, kind):
    ref = ElementRef(1, kind, 7)
    gateway.names[ref] = "general"
    service = make_service(gateway, store, "🎲")

    service.decorate(ref)
    assert gateway.names[ref] == "🎲 general 🎲"
    service.restore(ref)

    assert gateway.names[ref] == "general"


@pytest.mark.parametrize("kind", KINDS)
def test_decorating_an_already_decorated_element_changes_nothing_and_says_why(
        gateway, store, kind):
    ref = ElementRef(1, kind, 7)
    gateway.names[ref] = "general"
    service = make_service(gateway, store, "🎲", "🔥")
    service.decorate(ref)

    result = service.decorate(ref)

    assert gateway.names[ref] == "🎲 general 🎲"
    assert len(gateway.renames) == 1
    assert not result.decorated
    assert "Redécoration" in result.message


@pytest.mark.parametrize("kind", KINDS)
def test_human_rename_is_recognized_as_new_nom_original_on_next_decoration(
        gateway, store, kind):
    ref = ElementRef(1, kind, 7)
    gateway.names[ref] = "general"
    service = make_service(gateway, store, "🎲", "🔥")
    service.decorate(ref)
    gateway.names[ref] = "lounge"

    result = service.decorate(ref)

    assert result.decorated
    assert gateway.names[ref] == "🔥 lounge 🔥"
    assert store.get(ref).original_name == "lounge"
