from decorator_bot.ports import ElementRef
from decorator_bot.service import DecorationService
from decorator_bot.sqlite_store import SqliteDecorationStore
from tests.fakes import FakeClock, FakeGuildGateway, FakeRandom

CHAN = ElementRef(guild_id=1, kind="text_channel", id=7)


def setup(name, max_length):
    gateway = FakeGuildGateway(max_length=max_length)
    gateway.names[CHAN] = name
    store = SqliteDecorationStore(":memory:")
    service = DecorationService(gateway, store, FakeRandom("🎲"), FakeClock())
    return gateway, store, service


# "abc" is 3 chars: Préfixe "🎲 abc" = 5, Encadrement "🎲 abc 🎲" = 7.

def test_encadrement_is_used_when_it_fits_exactly_the_maximum_length():
    gateway, store, service = setup("abc", 7)

    result = service.decorate(CHAN)

    assert gateway.names[CHAN] == "🎲 abc 🎲"
    assert result.decorated
    assert store.get(CHAN).decorated_name == "🎲 abc 🎲"
    assert store.get(CHAN).icons == "🎲"


def test_falls_back_to_prefixe_when_encadrement_is_one_char_too_long():
    gateway, _, service = setup("abc", 6)

    assert service.decorate(CHAN).decorated
    assert gateway.names[CHAN] == "🎲 abc"


def test_prefixe_is_used_when_it_fits_exactly_the_maximum_length():
    gateway, _, service = setup("abc", 5)

    assert service.decorate(CHAN).decorated
    assert gateway.names[CHAN] == "🎲 abc"


def test_skips_with_a_reason_when_even_a_prefixe_is_one_char_too_long():
    gateway, store, service = setup("abc", 4)

    result = service.decorate(CHAN)

    assert not result.decorated
    assert result.skip_reason == "name_too_long"
    assert gateway.names[CHAN] == "abc"  # never truncated, never renamed
    assert gateway.renames == []
    assert store.get(CHAN) is None


def test_maximum_length_is_asked_per_element_kind():
    gateway = FakeGuildGateway()
    gateway.max_name_length = lambda kind: {"text_channel": 100, "role": 4}[kind]
    role = ElementRef(1, "role", 9)
    gateway.names[role] = "abc"
    service = DecorationService(gateway, SqliteDecorationStore(":memory:"),
                                FakeRandom("🎲"), FakeClock())

    assert service.decorate(role).skip_reason == "name_too_long"
