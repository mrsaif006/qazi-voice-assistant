"""SQLite-backed durable memory store."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class SQLiteMemoryStore:
    """Small durable memory database."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def add(self, kind: str, content: str, importance: int = 1) -> None:
        """Add a memory record."""
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                "INSERT INTO memories(kind, content, importance) VALUES (?, ?, ?)",
                (kind, content, importance),
            )

    def recent(self, limit: int = 8) -> list[dict[str, Any]]:
        """Return recent memory records."""
        with sqlite3.connect(self.path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT kind, content, importance, created_at FROM memories ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def _init_db(self) -> None:
        """Create database schema if needed."""
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kind TEXT NOT NULL,
                    content TEXT NOT NULL,
                    importance INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
