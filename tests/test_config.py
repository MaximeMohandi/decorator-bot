import pytest

from decorator_bot.config import MissingToken, load_dotenv, read_token


def test_token_is_read_from_discord_token():
    assert read_token({"DISCORD_TOKEN": " abc "}) == "abc"


@pytest.mark.parametrize("env", [{}, {"DISCORD_TOKEN": ""}, {"DISCORD_TOKEN": "   "}])
def test_missing_or_blank_token_gives_bilingual_error_without_secret(env):
    with pytest.raises(MissingToken) as error:
        read_token(env)
    assert "DISCORD_TOKEN" in str(error.value)
    assert "manquante" in str(error.value) and "missing" in str(error.value)


def test_dotenv_fills_missing_values_but_never_overrides(tmp_path):
    path = tmp_path / ".env"
    path.write_text("# comment\nDISCORD_TOKEN='from-file'\nOTHER=\"x\"\nKEPT=file\n")
    env = {"KEPT": "shell"}
    load_dotenv(str(path), env)
    assert env == {"KEPT": "shell", "DISCORD_TOKEN": "from-file", "OTHER": "x"}


def test_missing_dotenv_is_ignored(tmp_path):
    env = {}
    load_dotenv(str(tmp_path / "nope"), env)
    assert env == {}
