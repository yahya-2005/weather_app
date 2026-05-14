"""Data models representing weather information returned by the API."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class WeatherData:
    """Normalised weather data for the current conditions in a city."""

    city: str = ""
    country: str = ""
    temperature: float = 0.0
    feels_like: float = 0.0
    temp_min: float = 0.0
    temp_max: float = 0.0
    condition: str = ""
    description: str = ""
    icon: str = ""
    humidity: int = 0
    wind_speed: float = 0.0
    pressure: int = 0
    visibility: int = 0
    sunrise: int = 0
    sunset: int = 0
    dt: int = 0
    lat: float = 0.0
    lon: float = 0.0
    cod: int = 200

    @property
    def sunrise_time(self) -> str:
        """Return formatted sunrise time (HH:MM)."""
        if self.sunrise:
            return datetime.fromtimestamp(self.sunrise).strftime("%H:%M")
        return "--:--"

    @property
    def sunset_time(self) -> str:
        """Return formatted sunset time (HH:MM)."""
        if self.sunset:
            return datetime.fromtimestamp(self.sunset).strftime("%H:%M")
        return "--:--"

    @property
    def visibility_km(self) -> str:
        """Return visibility in kilometres."""
        return f"{self.visibility / 1000:.1f} km"

    @property
    def is_daytime(self) -> bool:
        """Return True if the icon indicates daytime."""
        return self.icon.endswith("d") if self.icon else True

    @classmethod
    def from_api(cls, data: dict) -> "WeatherData":
        """Build an instance from the OpenWeatherMap current-weather JSON."""
        main = data.get("main", {})
        wind = data.get("wind", {})
        weather = data.get("weather", [{}])[0]
        sys_info = data.get("sys", {})

        return cls(
            city=data.get("name", ""),
            country=sys_info.get("country", ""),
            temperature=main.get("temp", 0.0),
            feels_like=main.get("feels_like", 0.0),
            temp_min=main.get("temp_min", 0.0),
            temp_max=main.get("temp_max", 0.0),
            condition=weather.get("main", ""),
            description=weather.get("description", "").capitalize(),
            icon=weather.get("icon", "01d"),
            humidity=main.get("humidity", 0),
            wind_speed=wind.get("speed", 0.0),
            pressure=main.get("pressure", 0),
            visibility=data.get("visibility", 0),
            sunrise=sys_info.get("sunrise", 0),
            sunset=sys_info.get("sunset", 0),
            dt=data.get("dt", 0),
            lat=data.get("coord", {}).get("lat", 0.0),
            lon=data.get("coord", {}).get("lon", 0.0),
            cod=data.get("cod", 200),
        )


@dataclass
class ForecastItem:
    """A single entry in a multi-day or hourly forecast."""

    dt: int = 0
    temperature: float = 0.0
    feels_like: float = 0.0
    temp_min: float = 0.0
    temp_max: float = 0.0
    condition: str = ""
    description: str = ""
    icon: str = ""
    humidity: int = 0
    wind_speed: float = 0.0
    pressure: int = 0

    @property
    def time(self) -> str:
        """Return formatted time (HH:MM)."""
        return datetime.fromtimestamp(self.dt).strftime("%H:%M")

    @property
    def day_name(self) -> str:
        """Return abbreviated day name (Mon, Tue, …)."""
        return datetime.fromtimestamp(self.dt).strftime("%a")

    @property
    def date_str(self) -> str:
        """Return formatted date (DD/MM)."""
        return datetime.fromtimestamp(self.dt).strftime("%d/%m")

    @classmethod
    def from_api(cls, data: dict) -> "ForecastItem":
        """Build from one entry of the API forecast list."""
        main = data.get("main", {})
        weather = data.get("weather", [{}])[0]

        return cls(
            dt=data.get("dt", 0),
            temperature=main.get("temp", 0.0),
            feels_like=main.get("feels_like", 0.0),
            temp_min=main.get("temp_min", 0.0),
            temp_max=main.get("temp_max", 0.0),
            condition=weather.get("main", ""),
            description=weather.get("description", "").capitalize(),
            icon=weather.get("icon", "01d"),
            humidity=main.get("humidity", 0),
            wind_speed=data.get("wind", {}).get("speed", 0.0),
            pressure=main.get("pressure", 0),
        )


@dataclass
class ForecastData:
    """Container for a list of forecast items and metadata."""

    items: list[ForecastItem] = field(default_factory=list)
    city: str = ""
    country: str = ""

    @classmethod
    def from_api(cls, data: dict) -> "ForecastData":
        """Build from the OpenWeatherMap 5-day / 3-hour forecast JSON."""
        city_info = data.get("city", {})
        items = [ForecastItem.from_api(entry) for entry in data.get("list", [])]
        return cls(
            items=items,
            city=city_info.get("name", ""),
            country=city_info.get("country", ""),
        )

    def daily_summary(self) -> list[ForecastItem]:
        """Aggregate 3-hour entries into one representative entry per day."""
        from collections import OrderedDict

        days: OrderedDict[str, list[ForecastItem]] = OrderedDict()
        for item in self.items:
            day = item.date_str
            if day not in days:
                days[day] = []
            days[day].append(item)

        summary: list[ForecastItem] = []
        for day, entries in days.items():
            midday = next(
                (e for e in entries if 11 <= int(e.time.split(":")[0]) <= 14),
                entries[len(entries) // 2],
            )
            summary.append(midday)
        return summary[:5]
