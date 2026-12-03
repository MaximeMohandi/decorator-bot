"""Entrypoint: python -m decorator_bot. Needs DISCORD_TOKEN; DB path from DECORATOR_DB_PATH."""
import logging
import os
import sys

from decorator_bot.config import MissingToken, load_dotenv, read_token
from decorator_bot.sqlite_store import database_path


def main() -> int:
    load_dotenv()  # optional ./.env; real environment variables win
    try:
        token = read_token(os.environ)
    except MissingToken as error:
        print(error, file=sys.stderr)
        return 1
    from decorator_bot.bot import DecoratorBot

    import discord

    discord.utils.setup_logging(level=logging.INFO, root=True)  # our loggers too, not only discord's
    DecoratorBot(database_path()).run(token, log_handler=None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
