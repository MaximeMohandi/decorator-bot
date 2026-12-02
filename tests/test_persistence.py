import pytest

from decorator_bot.ports import ElementRef
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore, database_path
from tests.fakes import FailingSaveStore, FakeClock, FakeGuildGateway, FakeRandom

BOB = ElementRef(guild_id=1, kind="member", id=42)


def make_service(gateway, store, *icons):
    return DecorationService(gateway, store, FakeRandom(*icons), FakeClock())


def test_restauration_of_member_without_nickname_survives_restart(tmp_path):
    path = str(tmp_path / "bot.db")
    gateway = FakeGuildGateway()
    gateway.names[BOB] = None
    make_service(gateway, SqliteDecorationStore(path), "🎲").decorate(BOB)

    make_service(gateway, SqliteDecorationStore(path)).restore(BOB)

    assert gateway.names[BOB] is None


def test_human_rename_is_still_respected_after_restart(tmp_path):
    path = str(tmp_path / "bot.db")
    gateway = FakeGuildGateway()
    gateway.names[BOB] = "Bob"
    make_service(gateway, SqliteDecorationStore(path), "🎲").decorate(BOB)
    gateway.names[BOB] = "Robert"

    make_service(gateway, SqliteDecorationStore(path)).restore(BOB)

    assert gateway.names[BOB] == "Robert"


def test_first_start_creates_missing_database_directory(tmp_path):
    path = tmp_path / "data" / "nested" / "bot.db"

    SqliteDecorationStore(str(path))

    assert path.exists()


def test_database_path_is_read_from_environment():
    assert database_path({"DECORATOR_DB_PATH": "/data/x.db"}) == "/data/x.db"


def test_database_path_has_a_default_when_not_configured():
    assert database_path({}) == "decorator.db"


def test_failed_rename_leaves_no_record():
    gateway = FakeGuildGateway()
    store = SqliteDecorationStore(":memory:")
    gateway.names[BOB] = "Bob"
    gateway.fail_rename(BOB, PermissionError("Missing Permissions"))

    with pytest.raises(PermissionError):
        make_service(gateway, store, "🎲").decorate(BOB)

    assert store.get(BOB) is None and gateway.names[BOB] == "Bob"


def test_failed_save_never_renames_the_element():
    gateway = FakeGuildGateway()
    store = FailingSaveStore(SqliteDecorationStore(":memory:"))
    gateway.names[BOB] = "Bob"

    with pytest.raises(OSError):
        make_service(gateway, store, "🎲").decorate(BOB)

    assert gateway.names[BOB] == "Bob" and gateway.renames == []
