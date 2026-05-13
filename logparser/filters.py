"""Filtering engine for log events."""

from datetime import datetime
from typing import Any


class FilterEngine:
    """Chainable filter engine for log events."""

    def __init__(self):
        self._filters: list[callable] = []

    def by_event_id(self, ids: list[int]) -> "FilterEngine":
        self._filters.append(lambda e: e.get("event_id") in ids)
        return self

    def by_level(self, levels: list[str]) -> "FilterEngine":
        levels_lower = [l.lower() for l in levels]
        self._filters.append(lambda e: e.get("level", "").lower() in levels_lower)
        return self

    def by_source(self, sources: list[str]) -> "FilterEngine":
        self._filters.append(lambda e: any(s.lower() in e.get("source", "").lower() for s in sources))
        return self

    def by_date_range(self, start: datetime, end: datetime) -> "FilterEngine":
        self._filters.append(
            lambda e: e.get("timestamp") is not None and start <= e["timestamp"] <= end
        )
        return self

    def by_keyword(self, keyword: str) -> "FilterEngine":
        self._filters.append(lambda e: keyword.lower() in e.get("message", "").lower())
        return self

    def by_user(self, user: str) -> "FilterEngine":
        self._filters.append(lambda e: user.lower() in e.get("user", "").lower())
        return self

    def apply(self, events: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result = events
        for f in self._filters:
            result = [e for e in result if f(e)]
        return result
