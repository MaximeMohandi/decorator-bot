"""Entrypoint: python -m decorator_bot. Needs DISCORD_TOKEN; DB path from DECORATOR_DB_PATH."""
import os
import sys

from decorator_bot.sqlite_store import database_path


def main() -> int:
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        print("DISCORD_TOKEN n'est pas défini.", file=sys.stderr)
        return 1
    from decorator_bot.bot import DecoratorBot

    DecoratorBot(database_path()).run(token)
    return 0


if __name__ == "__main__":
    sys.exit(main())
