"""Shared constants used across the application."""

from typing import Final

WEATHER_CODES: Final[dict[str, str]] = {
    "01d": "clear_sky_day",
    "01n": "clear_sky_night",
    "02d": "few_clouds_day",
    "02n": "few_clouds_night",
    "03d": "scattered_clouds",
    "03n": "scattered_clouds",
    "04d": "broken_clouds",
    "04n": "broken_clouds",
    "09d": "shower_rain",
    "09n": "shower_rain",
    "10d": "rain_day",
    "10n": "rain_night",
    "11d": "thunderstorm",
    "11n": "thunderstorm",
    "13d": "snow",
    "13n": "snow",
    "50d": "mist",
    "50n": "mist",
}

GRADIENTS: Final[dict[str, tuple[str, str]]] = {
    "clear_sky_day": ("#f7b733", "#fc4a1a"),
    "clear_sky_night": ("#0f2027", "#203a43"),
    "few_clouds_day": ("#4facfe", "#00f2fe"),
    "few_clouds_night": ("#2c3e50", "#3498db"),
    "scattered_clouds": ("#bdc3c7", "#2c3e50"),
    "broken_clouds": ("#636363", "#a2ab58"),
    "shower_rain": ("#3a7bd5", "#3a6073"),
    "rain_day": ("#4e65ff", "#92effd"),
    "rain_night": ("#0f0c29", "#302b63"),
    "thunderstorm": ("#141e30", "#243b55"),
    "snow": ("#e6dada", "#274046"),
    "mist": ("#757f9a", "#d7dde8"),
    "default": ("#667eea", "#764ba2"),
}

THEMES: Final[dict[str, dict[str, str]]] = {
    "dark": {
        "bg": "#1a1a2e",
        "fg": "#ffffff",
        "card_bg": "rgba(255, 255, 255, 0.08)",
        "card_border": "rgba(255, 255, 255, 0.12)",
        "accent": "#4facfe",
        "secondary": "#a0a0b8",
        "input_bg": "rgba(255, 255, 255, 0.06)",
        "hover": "rgba(255, 255, 255, 0.15)",
    },
    "light": {
        "bg": "#f0f2f5",
        "fg": "#1a1a2e",
        "card_bg": "rgba(255, 255, 255, 0.70)",
        "card_border": "rgba(0, 0, 0, 0.08)",
        "accent": "#4facfe",
        "secondary": "#6b7280",
        "input_bg": "rgba(255, 255, 255, 0.80)",
        "hover": "rgba(0, 0, 0, 0.05)",
    },
}

UNIT_SYMBOLS: Final[dict[str, dict[str, str]]] = {
    "metric": {"temp": "°C", "speed": "m/s", "label": "Celsius"},
    "imperial": {"temp": "°F", "speed": "mph", "label": "Fahrenheit"},
}
