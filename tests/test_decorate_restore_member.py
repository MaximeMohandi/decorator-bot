import pytest

from decorator_bot.ports import ElementRef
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


def make_service(gateway, store, *icons):
    return DecorationService(gateway, store, FakeRandom(*icons), FakeClock())


def test_decorating_a_member_adds_a_random_icone_framing_the_name(gateway, store):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, "🎲")

    service.decorate(BOB)

    assert gateway.names[BOB] == "🎲 Bob 🎲"


def test_decoration_persists_original_name_icon_and_decorated_name(gateway, store):
    gateway.names[BOB] = "Bob"
    make_service(gateway, store, "🎲").decorate(BOB)

    record = store.get(BOB)

    assert (record.original_name, record.icons, record.decorated_name) == (
        "Bob", "🎲", "🎲 Bob 🎲")


def test_restauration_brings_back_the_nom_original(gateway, store):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, "🎲")
    service.decorate(BOB)

    service.restore(BOB)

    assert gateway.names[BOB] == "Bob"


def test_restauration_survives_a_new_service_instance_on_same_database(gateway, tmp_path):
    path = str(tmp_path / "bot.db")
    gateway.names[BOB] = "Bob"
    make_service(gateway, SqliteDecorationStore(path), "🎲").decorate(BOB)

    make_service(gateway, SqliteDecorationStore(path)).restore(BOB)

    assert gateway.names[BOB] == "Bob"


def test_member_without_nickname_has_no_nickname_after_restauration(gateway, store):
    gateway.names[BOB] = None
    service = make_service(gateway, store, "🎲")

    service.decorate(BOB)
    assert gateway.names[BOB] == "🎲"
    service.restore(BOB)

    assert gateway.names[BOB] is None


def test_name_changed_by_a_human_is_left_untouched_by_restauration(gateway, store):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, "🎲")
    service.decorate(BOB)
    gateway.names[BOB] = "Robert"

    service.restore(BOB)

    assert gateway.names[BOB] == "Robert"


def test_skipped_restoration_keeps_the_record_intact(gateway, store):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, "🎲", "🔥")
    service.decorate(BOB)
    before = store.get(BOB)
    gateway.names[BOB] = "Robert"

    service.restore(BOB)

    assert store.get(BOB) == before  # ADR 0002: the Nom original is never lost
    assert service.decorate(BOB).decorated  # decorating again adopts "Robert"
    assert store.get(BOB).original_name == "Robert"
