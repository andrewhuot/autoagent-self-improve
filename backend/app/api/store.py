"""In-memory store for all entities.

Replaces SQLAlchemy for now — every entity is stored in a dict keyed by
(entity_type, id).  Thread-safe enough for a single-process dev server.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _new_id() -> str:
    return str(uuid.uuid4())


class InMemoryStore:
    """Simple dict-backed store partitioned by entity type."""

    def __init__(self) -> None:
        self._data: dict[str, dict[str, dict[str, Any]]] = {}

    # -- low-level --------------------------------------------------------

    def _bucket(self, entity_type: str) -> dict[str, dict[str, Any]]:
        if entity_type not in self._data:
            self._data[entity_type] = {}
        return self._data[entity_type]

    def put(self, entity_type: str, entity_id: str, data: dict[str, Any]) -> dict[str, Any]:
        self._bucket(entity_type)[entity_id] = data
        return data

    def get(self, entity_type: str, entity_id: str) -> dict[str, Any] | None:
        return self._bucket(entity_type).get(entity_id)

    def list(self, entity_type: str, **filters: Any) -> list[dict[str, Any]]:
        items = list(self._bucket(entity_type).values())
        for key, value in filters.items():
            if value is not None:
                items = [i for i in items if i.get(key) == value]
        return items

    def delete(self, entity_type: str, entity_id: str) -> bool:
        bucket = self._bucket(entity_type)
        if entity_id in bucket:
            del bucket[entity_id]
            return True
        return False

    def count(self, entity_type: str, **filters: Any) -> int:
        return len(self.list(entity_type, **filters))

    def clear(self) -> None:
        self._data.clear()


# Global singleton
store = InMemoryStore()
