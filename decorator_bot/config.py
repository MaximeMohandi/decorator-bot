"""Configuration: bot token and optional .env file."""
from __future__ import annotations

import os
from collections.abc import MutableMapping

TOKEN_VARIABLE = "DISCORD_TOKEN"


class MissingToken(Exception):
    def __init__(self):
        super().__init__(
            f"Variable d'environnement {TOKEN_VARIABLE} manquante ou vide : "
            f"voir le README. / Environment variable {TOKEN_VARIABLE} is missing or empty: "
            "see the README.")


def read_token(env) -> str:
    token = env.get(TOKEN_VARIABLE, "").strip()
    if not token:
        raise MissingToken()
    return token


def load_dotenv(path: str = ".env", env: MutableMapping[str, str] | None = None) -> None:
    """Optional KEY=VALUE file; real environment variables always win."""
    env = os.environ if env is None else env
    try:
        with open(path, encoding="utf-8") as file:
            lines = file.read().splitlines()
    except OSError:
        return
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        env.setdefault(key.strip(), value)
