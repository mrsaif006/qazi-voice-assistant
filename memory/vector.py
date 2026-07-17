"""Vector memory placeholder."""

from __future__ import annotations


class VectorMemoryStore:
    """Future semantic memory store."""

    def search(self, query: str, limit: int = 5) -> list[str]:
        """Search semantic memory."""
        raise NotImplementedError("Vector memory is not configured yet.")
