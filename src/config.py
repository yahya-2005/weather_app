"""Application configuration loaded from environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")


class Settings:
    """Global application settings loaded from environment."""

    API_KEY: str = os.getenv("OPENWEATHER_API_KEY", "")
    BASE_URL: str = "https://api.openweathermap.org/data/2.5"
    ICON_URL: str = "https://openweathermap.org/img/wn/{icon}@2x.png"
    GEO_URL: str = "https://api.openweathermap.org/geo/1.0/direct"

    REQUEST_TIMEOUT: int = 10
    CACHE_DURATION: int = 600
    AUTO_REFRESH_INTERVAL: int = 600_000

    APP_NAME: str = "WeatherSphere"
    APP_GEOMETRY: str = "1200x800"
    APP_MIN_WIDTH: int = 900
    APP_MIN_HEIGHT: int = 600

    PREFERENCES_FILE: str = str(
        Path.home() / ".weather_app_preferences.json"
    )

    @classmethod
    def validate(cls) -> None:
        """Validate that critical settings are present."""
        if not cls.API_KEY:
            raise RuntimeError(
                "OPENWEATHER_API_KEY is not set. Create a .env file "
                "and add OPENWEATHER_API_KEY=your_key_here"
            )


settings = Settings()
