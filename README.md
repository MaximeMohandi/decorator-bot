# Discord Decorator Bot

Bot Discord qui ajoute des icônes aux noms sans jamais retirer le texte d'origine. Voir `GLOSSARY.md` et `docs/adr/`.

## Tests

Python 3.11+ and pytest (discord.py is installed with the project).

```
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Tests run at two seams: the French message formatting (`decorator_bot/messages.py`), and
`DecorationService` with a fake guild gateway, in-memory SQLite, and fake random and clock (`tests/fakes.py`). The discord.py glue and adapter are not unit tested.

## Running

```
DISCORD_TOKEN=... python -m decorator_bot
```

Or `docker compose up --build` with `DISCORD_TOKEN` in the environment or a `.env` file; the database lives on the `decorator-data` volume.

In the Discord developer portal, enable the privileged **Server Members Intent**. Invite the bot with the `applications.commands` and `bot` scopes and the permissions Manage Nicknames, Manage Channels and Manage Roles; place its role above the roles it should decorate (the server owner's nickname can never be changed).

Slash commands (manage-server permission required): `/décorer`, `/restaurer`, `/redécorer` (each with one option among `membre`, `role`, `salon`; `salon` also takes a catégorie), `/décorer-tout`, `/restaurer-tout`.

## Configuration

`DISCORD_TOKEN` is the bot token (required).

`DECORATOR_DB_PATH` sets the SQLite file (default `decorator.db`); the schema and parent directory are created on first start. In Docker it points at the `/data` volume.

## Layout

- `decorator_bot/ports.py`: `ElementRef`, `DecorationRecord`, ports (`GuildGateway`, `DecorationStore`, `Clock`, `RandomSource`)
- `decorator_bot/service.py`: `DecorationService`
- `decorator_bot/sqlite_store.py`: `SqliteDecorationStore`
- `decorator_bot/icons.py`: Icône pool
- `decorator_bot/messages.py`: French answers (results, remaining wait, bulk summaries)
- `decorator_bot/discord_gateway.py`: `GuildGateway` on discord.py
- `decorator_bot/bot.py`, `__main__.py`: slash commands and entrypoint
- `decorator_bot/naming.py`: Encadrement / Préfixe name building
