"""Long-term memory facade for Qazi."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from config import MemoryConfig
from memory.sqlite import SQLiteMemoryStore


@dataclass(frozen=True)
class MemoryRecord:
    """A remembered fact or interaction."""

    kind: str
    content: str
    importance: int = 1


class MemoryService:
    """Keeps durable memories separate from temporary conversation context."""

    def __init__(self, config: MemoryConfig) -> None:
        self.store = SQLiteMemoryStore(config.db_path)

    def remember_interaction(self, user_text: str, assistant_text: str) -> None:
        """Persist a lightweight interaction trace."""
        timestamp = datetime.now(timezone.utc).isoformat()
        self.store.add("interaction", f"{timestamp}\nUser: {user_text}\nQazi: {assistant_text}", importance=1)

    def remember_fact(self, kind: str, content: str, importance: int = 5) -> None:
        """Persist a durable user/project preference."""
        self.store.add(kind, content, importance=importance)

    def recent_context(self, limit: int = 8) -> list[str]:
        """Return recent interaction snippets for planning context."""
        return [item["content"] for item in self.store.recent(limit=limit)]
