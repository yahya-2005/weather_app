"""API client for fetching weather data from OpenWeatherMap."""

from __future__ import annotations

import io
import time
from typing import Optional

import requests
from PIL import Image

from src.config import settings
from src.models import ForecastData, WeatherData


class WeatherAPIClient:
    """Thread-safe client for the OpenWeatherMap API with response caching."""

    def __init__(self) -> None:
        self._session = requests.Session()
        self._cache: dict[str, tuple[float, object]] = {}
        self._icon_cache: dict[str, Image.Image] = {}

    def _fetch(self, url: str, params: dict[str, str | int]) -> dict:
        """Perform a GET request and return JSON, respecting timeouts."""
        params["appid"] = settings.API_KEY
        resp = self._session.get(url, params=params, timeout=settings.REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json()

    def _cached_fetch(
        self, cache_key: str, url: str, params: dict[str, str | int]
    ) -> dict:
        """Return cached data if fresh, otherwise fetch and cache."""
        now = time.time()
        if cache_key in self._cache:
            timestamp, data = self._cache[cache_key]
            if now - timestamp < settings.CACHE_DURATION:
                return data  # type: ignore[return-value]

        data = self._fetch(url, params)
        self._cache[cache_key] = (now, data)
        return data

    def get_current_weather(self, city: str, units: str = "metric") -> WeatherData:
        """Fetch current weather for *city* and return a ``WeatherData``."""
        if not city.strip():
            raise ValueError("City name cannot be empty.")

        key = f"current:{city.strip().lower()}:{units}"
        data = self._cached_fetch(
            key,
            f"{settings.BASE_URL}/weather",
            {"q": city.strip(), "units": units},
        )

        if int(data.get("cod", 200)) == 404:
            raise ValueError(f"City '{city}' not found.")

        return WeatherData.from_api(data)

    def get_forecast(self, city: str, units: str = "metric") -> ForecastData:
        """Fetch 5-day / 3-hour forecast and return a ``ForecastData``."""
        if not city.strip():
            raise ValueError("City name cannot be empty.")

        key = f"forecast:{city.strip().lower()}:{units}"
        data = self._cached_fetch(
            key,
            f"{settings.BASE_URL}/forecast",
            {"q": city.strip(), "units": units},
        )

        return ForecastData.from_api(data)

    def fetch_icon(self, icon_code: str, size: int = 64) -> Optional[Image.Image]:
        """Download and return a weather icon as a PIL ``Image`` (cached)."""
        if icon_code in self._icon_cache:
            return self._icon_cache[icon_code]

        url = settings.ICON_URL.format(icon=icon_code)
        try:
            resp = self._session.get(url, timeout=settings.REQUEST_TIMEOUT)
            resp.raise_for_status()
            img = Image.open(io.BytesIO(resp.content)).convert("RGBA")

            if size != 64:
                img = img.resize((size, size), Image.LANCZOS)

            self._icon_cache[icon_code] = img
            return img
        except requests.RequestException:
            return None

    def clear_cache(self) -> None:
        """Invalidate all cached API responses and icons."""
        self._cache.clear()
        self._icon_cache.clear()
