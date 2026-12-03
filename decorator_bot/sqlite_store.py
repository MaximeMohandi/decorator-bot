"""SQLite implementation of the DecorationStore port."""
from __future__ import annotations

import os
import sqlite3
from collections.abc import Mapping
from datetime import datetime

from decorator_bot.ports import DecorationRecord, ElementKind, ElementRef

_SCHEMA = """
CREATE TABLE IF NOT EXISTS decoration (
    guild_id INTEGER NOT NULL,
    kind TEXT NOT NULL,
    element_id INTEGER NOT NULL,
    original_name TEXT,
    icons TEXT NOT NULL,
    decorated_name TEXT NOT NULL,
    decorated_at TEXT NOT NULL,
    PRIMARY KEY (guild_id, kind, element_id)
)
"""


def database_path(env: Mapping[str, str] | None = None) -> str:
    """Database file location, configurable for the Docker volume."""
    env = os.environ if env is None else env
    return env.get("DECORATOR_DB_PATH", "decorator.db")


class SqliteDecorationStore:
    def __init__(self, path: str):
        if path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self._db = sqlite3.connect(path)
        self._db.execute(_SCHEMA)
        self._db.commit()

    def get(self, ref: ElementRef) -> DecorationRecord | None:
        row = self._db.execute(
            "SELECT original_name, icons, decorated_name, decorated_at FROM decoration"
            " WHERE guild_id=? AND kind=? AND element_id=?",
            (ref.guild_id, ref.kind, ref.id),
        ).fetchone()
        if row is None:
            return None
        return DecorationRecord(ref, row[0], row[1], row[2], datetime.fromisoformat(row[3]))

    def save(self, record: DecorationRecord) -> None:
        r = record.ref
        self._db.execute(
            "INSERT OR REPLACE INTO decoration VALUES (?,?,?,?,?,?,?)",
            (r.guild_id, r.kind, r.id, record.original_name, record.icons,
             record.decorated_name, record.decorated_at.isoformat()),
        )
        self._db.commit()

    def list_for_guild(self, guild_id: int) -> list[DecorationRecord]:
        rows = self._db.execute(
            "SELECT kind, element_id, original_name, icons, decorated_name, decorated_at"
            " FROM decoration WHERE guild_id=?", (guild_id,)).fetchall()
        return [DecorationRecord(ElementRef(guild_id, ElementKind(r[0]), r[1]), r[2], r[3], r[4],
                                 datetime.fromisoformat(r[5])) for r in rows]

    def count(self) -> int:
        return self._db.execute("SELECT COUNT(*) FROM decoration").fetchone()[0]

    def delete(self, ref: ElementRef) -> None:
        self._db.execute(
            "DELETE FROM decoration WHERE guild_id=? AND kind=? AND element_id=?",
            (ref.guild_id, ref.kind, ref.id),
        )
        self._db.commit()
