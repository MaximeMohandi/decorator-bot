# Discord Decorator Bot

Bot Discord qui ajoute des icônes aux noms sans jamais retirer le texte d'origine. Voir `GLOSSARY.md` et `docs/adr/`.

## Tests

Python 3.11+ and pytest. No Discord library is needed yet.

```
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Tests run at one seam: `DecorationService` with a fake guild gateway, in-memory SQLite, and fake random and clock (`tests/fakes.py`).

## Configuration

`DECORATOR_DB_PATH` sets the SQLite file (default `decorator.db`); the schema and parent directory are created on first start. In Docker it points at the `/data` volume.

## Layout

- `decorator_bot/ports.py`: `ElementRef`, `DecorationRecord`, ports (`GuildGateway`, `DecorationStore`, `Clock`, `RandomSource`)
- `decorator_bot/service.py`: `DecorationService`
- `decorator_bot/sqlite_store.py`: `SqliteDecorationStore`
- `decorator_bot/icons.py`: Icône pool
- `decorator_bot/naming.py`: Encadrement / Préfixe name building
