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

## Bot token

The token is read from the `DISCORD_TOKEN` environment variable. If it is missing or blank, the bot exits with a French/English error (the token is never printed).

Locally, either export it or put it in a `.env` file (copy `.env.example`; `.env` is gitignored). A `.env` in the working directory is loaded automatically, and real environment variables take precedence:

```
cp .env.example .env   # then edit DISCORD_TOKEN
python -m decorator_bot
# or: DISCORD_TOKEN=... python -m decorator_bot
```

With Docker, `docker-compose.yml` loads `.env` through `env_file` (optional file), so `docker compose up --build` picks it up (the shell's variables are not forwarded; use the file). With plain Docker, pass `-e DISCORD_TOKEN=...` or `--env-file .env` to `docker run`. The `.env` file is not copied into the image. The database lives on the `decorator-data` volume.

## Running

In the Discord developer portal, enable the privileged **Server Members Intent**. Invite the bot with the `applications.commands` and `bot` scopes and the permissions Manage Nicknames, Manage Channels and Manage Roles; place its role above the roles it should decorate (the server owner's nickname can never be changed).

Slash commands (manage-server permission required): `/décorer`, `/restaurer`, `/redécorer` (each with one option among `membre`, `role`, `salon`; `salon` also takes a catégorie), `/décorer-tout`, `/restaurer-tout`.

## Configuration

`DISCORD_TOKEN` is the bot token (required, see "Bot token").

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

## Restauration et erreurs

`/restaurer` ne touche un élément que si son nom est encore celui posé par le bot ; sinon il est ignoré et son enregistrement est conservé (ADR 0002). Les échecs de renommage indiquent leur cause (propriétaire du serveur, rôle du bot trop bas ou à égalité, permission manquante, délai dépassé) et sont loggés. Un seul `/décorer-tout` ou `/restaurer-tout` à la fois par serveur. Au démarrage, le bot logge le chemin de la base et le nombre de décorations enregistrées : si ce nombre est 0 alors que des éléments portent des icônes, c'est qu'il utilise une autre base (`DECORATOR_DB_PATH`).
