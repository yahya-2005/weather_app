"""Utility functions used across the application."""

from __future__ import annotations

import re
from typing import Optional

from src.constants import GRADIENTS, WEATHER_CODES


def sanitise_city_name(name: str) -> str:
    """Strip extra whitespace and reject obviously invalid input."""
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("City name cannot be empty.")
    if re.search(r"[0-9]", cleaned):
        raise ValueError("City name should not contain digits.")
    return cleaned


def map_weather_gradient(icon_code: str) -> tuple[str, str]:
    """Return a (start, end) hex colour pair for the given weather icon."""
    key = WEATHER_CODES.get(icon_code, "default")
    return GRADIENTS.get(key, GRADIENTS["default"])


def kelvin_to_celsius(k: float) -> float:
    """Convert Kelvin to Celsius."""
    return round(k - 273.15, 1)


def kelvin_to_fahrenheit(k: float) -> float:
    """Convert Kelvin to Fahrenheit."""
    return round((k - 273.15) * 9 / 5 + 32, 1)


def convert_temp(value: float, unit: str) -> float:
    """Return temperature rounded to one decimal place in *unit*."""
    if unit == "imperial":
        return round(value * 9 / 5 + 32, 1)
    return round(value, 1)


def format_wind(speed: float, unit: str) -> str:
    """Format wind speed with the appropriate unit label."""
    label = "mph" if unit == "imperial" else "m/s"
    return f"{speed:.1f} {label}"
