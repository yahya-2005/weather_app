"""Persistent user preferences manager using JSON storage."""

from __future__ import annotations

import json
import os
from typing import Any, Optional

from src.config import settings


class SettingsManager:
    """Loads, saves, and manages user preferences to a local JSON file."""

    _defaults: dict[str, Any] = {
        "theme": "dark",
        "unit": "metric",
        "last_city": "",
        "recent_searches": [],
    }

    def __init__(self, filepath: Optional[str] = None) -> None:
        self._filepath = filepath or settings.PREFERENCES_FILE
        self._data: dict[str, Any] = dict(self._defaults)
        self._load()

    def _load(self) -> None:
        """Read preferences from disk, falling back to defaults."""
        if os.path.isfile(self._filepath):
            try:
                with open(self._filepath, "r", encoding="utf-8") as fh:
                    stored = json.load(fh)
                self._data = {**self._defaults, **stored}
            except (json.JSONDecodeError, OSError):
                self._data = dict(self._defaults)

    def save(self) -> None:
        """Persist current preferences to disk."""
        try:
            with open(self._filepath, "w", encoding="utf-8") as fh:
                json.dump(self._data, fh, indent=2)
        except OSError:
            pass

    def get(self, key: str, default: Any = None) -> Any:
        """Return a preference value or *default* if missing."""
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Update a preference and persist."""
        self._data[key] = value
        self.save()

    def add_recent_search(self, city: str) -> None:
        """Add a city to the top of the recent-searches list (max 10)."""
        recent: list[str] = self._data.get("recent_searches", [])
        city_lower = city.strip().lower()

        if city_lower in (c.lower() for c in recent):
            recent = [c for c in recent if c.lower() != city_lower]
        recent.insert(0, city.strip())
        self._data["recent_searches"] = recent[:10]
        self.save()

    @property
    def theme(self) -> str:
        """Return the active theme name."""
        return str(self._data.get("theme", "dark"))

    @theme.setter
    def theme(self, value: str) -> None:
        self.set("theme", value)

    @property
    def unit(self) -> str:
        """Return the active unit system ('metric' or 'imperial')."""
        return str(self._data.get("unit", "metric"))

    @unit.setter
    def unit(self, value: str) -> None:
        self.set("unit", value)

    @property
    def last_city(self) -> str:
        """Return the last searched city."""
        return str(self._data.get("last_city", ""))

    @last_city.setter
    def last_city(self, value: str) -> None:
        self.set("last_city", value)

    @property
    def recent_searches(self) -> list[str]:
        """Return the list of recent searches."""
        return list(self._data.get("recent_searches", []))
