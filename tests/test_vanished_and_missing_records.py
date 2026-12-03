"""Records of vanished Éléments are purged by bulk runs; a missing record is explained."""
import pytest

from decorator_bot.ports import ElementRef
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore
from tests.fakes import FakeClock, FakeGuildGateway, FakeRandom

BOB = ElementRef(1, "member", 1)
GENERAL = ElementRef(1, "text_channel", 2)
OTHER_GUILD = ElementRef(2, "member", 9)


@pytest.fixture
def gateway():
    return FakeGuildGateway()


@pytest.fixture
def store():
    return SqliteDecorationStore(":memory:")


def make_service(gateway, store, *icons):
    return DecorationService(gateway, store, FakeRandom(*icons), FakeClock())


def test_restore_all_purges_records_of_elements_gone_from_the_server(gateway, store):
    gateway.names.update({BOB: "Bob", GENERAL: "general", OTHER_GUILD: "Zed"})
    service = make_service(gateway, store, "🎲", "🌟", "🔥")
    service.decorate(BOB)
    service.decorate(GENERAL)
    service.decorate(OTHER_GUILD)
    del gateway.names[GENERAL]  # channel deleted from the server

    report = service.restore_all(1)

    assert store.get(GENERAL) is None
    assert store.get(OTHER_GUILD) is not None  # other servers are untouched
    assert report.purged == 1
    assert (report.restored, report.skipped, report.failed) == (1, 0, 0)
    assert GENERAL not in report.entries


def test_restore_all_purges_nothing_when_every_element_still_exists(gateway, store):
    gateway.names[BOB] = "Bob"
    service = make_service(gateway, store, "🎲")
    service.decorate(BOB)

    assert service.restore_all(1).purged == 0


def test_not_decorated_message_mentions_a_possibly_different_database(gateway, store):
    gateway.names[BOB] = "Bob"

    result = make_service(gateway, store).restore(BOB)

    assert not result.restored
    assert result.message.startswith("Non décoré par le bot.")
    assert "base de données" in result.message


def test_store_counts_its_records(gateway, store):
    gateway.names.update({BOB: "Bob", GENERAL: "general"})
    service = make_service(gateway, store, "🎲", "🌟")
    assert store.count() == 0

    service.decorate(BOB)
    service.decorate(GENERAL)

    assert store.count() == 2
