"""The central store - the single place where the ground truth lives.

Deliberately boring: SQLite, one table for entities, one append-only table
for events (the audit trail). In an enterprise deployment this is swapped for
Postgres or a graph database inside the client's tenant; the interface stays.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeVar

from .model import KINDS, Entity

E = TypeVar("E", bound=Entity)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS entities (
    kind       TEXT NOT NULL,
    id         TEXT NOT NULL,
    data       TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (kind, id)
);
CREATE TABLE IF NOT EXISTS events (
    seq        INTEGER PRIMARY KEY AUTOINCREMENT,
    at         TEXT NOT NULL,
    actor      TEXT NOT NULL,
    action     TEXT NOT NULL,
    kind       TEXT NOT NULL,
    entity_id  TEXT NOT NULL,
    detail     TEXT
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, path: str | Path = "groundtruth.db"):
        self.path = Path(path)
        self.db = sqlite3.connect(self.path)
        self.db.executescript(_SCHEMA)

    # --- writes (always audited) -------------------------------------------

    def put(self, entity: Entity, actor: str, detail: str | None = None) -> None:
        exists = self.db.execute(
            "SELECT 1 FROM entities WHERE kind=? AND id=?", (entity.kind, entity.id)
        ).fetchone()
        self.db.execute(
            "INSERT OR REPLACE INTO entities (kind, id, data, updated_at) VALUES (?,?,?,?)",
            (entity.kind, entity.id, entity.model_dump_json(), _now()),
        )
        self._log(actor, "update" if exists else "create", entity.kind, entity.id, detail)

    def put_many(self, entities: list[Entity], actor: str) -> None:
        for e in entities:
            self.put(e, actor)
        self.db.commit()

    def clear(self, cls: type[Entity], actor: str) -> None:
        self.db.execute("DELETE FROM entities WHERE kind=?", (cls.kind,))
        self._log(actor, "clear", cls.kind, "*", None)
        self.db.commit()

    def commit(self) -> None:
        self.db.commit()

    def _log(self, actor: str, action: str, kind: str, entity_id: str, detail: str | None) -> None:
        self.db.execute(
            "INSERT INTO events (at, actor, action, kind, entity_id, detail) VALUES (?,?,?,?,?,?)",
            (_now(), actor, action, kind, entity_id, detail),
        )

    # --- reads -------------------------------------------------------------

    def get(self, cls: type[E], entity_id: str) -> E | None:
        row = self.db.execute(
            "SELECT data FROM entities WHERE kind=? AND id=?", (cls.kind, entity_id)
        ).fetchone()
        return cls.model_validate_json(row[0]) if row else None

    def all(self, cls: type[E]) -> list[E]:
        rows = self.db.execute(
            "SELECT data FROM entities WHERE kind=? ORDER BY id", (cls.kind,)
        ).fetchall()
        return [cls.model_validate_json(r[0]) for r in rows]

    def events(self, limit: int = 50) -> list[dict]:
        rows = self.db.execute(
            "SELECT seq, at, actor, action, kind, entity_id, detail FROM events "
            "ORDER BY seq DESC LIMIT ?",
            (limit,),
        ).fetchall()
        keys = ["seq", "at", "actor", "action", "kind", "entity_id", "detail"]
        return [dict(zip(keys, r)) for r in rows]

    def counts(self) -> dict[str, int]:
        rows = self.db.execute("SELECT kind, COUNT(*) FROM entities GROUP BY kind").fetchall()
        return {k: n for k, n in rows if k in KINDS}

    def export(self) -> dict[str, list[dict]]:
        """Full JSON export - the store is the system of record, not a black box."""
        return {k: [json.loads(e.model_dump_json()) for e in self.all(cls)] for k, cls in KINDS.items()}
