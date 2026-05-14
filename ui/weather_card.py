"""Main weather information card with glassmorphism styling."""

from __future__ import annotations

from typing import Optional

import customtkinter as ctk
from PIL import Image

from src.constants import UNIT_SYMBOLS
from src.models import WeatherData
from src.utils import convert_temp, format_wind, map_weather_gradient


class WeatherCard(ctk.CTkFrame):
    """Central card displaying the current weather conditions."""

    def __init__(self, master: ctk.CTk, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self._weather: Optional[WeatherData] = None
        self._unit: str = "metric"
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        self._icon_label = ctk.CTkLabel(self, text="", width=128, height=128)
        self._icon_label.grid(row=0, column=0, pady=(20, 5))

        self._temp_label = ctk.CTkLabel(
            self,
            text="--°",
            font=("Segoe UI", 64, "bold"),
        )
        self._temp_label.grid(row=1, column=0)

        self._feels_label = ctk.CTkLabel(
            self,
            text="Feels like --°",
            font=("Segoe UI", 15),
        )
        self._feels_label.grid(row=2, column=0, pady=(0, 10))

        self._condition_label = ctk.CTkLabel(
            self,
            text="---",
            font=("Segoe UI", 20, "bold"),
        )
        self._condition_label.grid(row=3, column=0)

        self._desc_label = ctk.CTkLabel(
            self,
            text="---",
            font=("Segoe UI", 13),
        )
        self._desc_label.grid(row=4, column=0, pady=(0, 15))

        details_frame = ctk.CTkFrame(self, fg_color="transparent")
        details_frame.grid(row=5, column=0, padx=30, pady=(0, 20), sticky="ew")
        details_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self._humidity_label = ctk.CTkLabel(
            details_frame, text="Humidity\n--%", font=("Segoe UI", 12), justify="center"
        )
        self._humidity_label.grid(row=0, column=0, padx=5)

        self._wind_label = ctk.CTkLabel(
            details_frame, text="Wind\n-- m/s", font=("Segoe UI", 12), justify="center"
        )
        self._wind_label.grid(row=0, column=1, padx=5)

        self._pressure_label = ctk.CTkLabel(
            details_frame, text="Pressure\n-- hPa", font=("Segoe UI", 12), justify="center"
        )
        self._pressure_label.grid(row=0, column=2, padx=5)

        self._visibility_label = ctk.CTkLabel(
            details_frame, text="Visibility\n-- km", font=("Segoe UI", 12), justify="center"
        )
        self._visibility_label.grid(row=0, column=3, padx=5)

        sun_frame = ctk.CTkFrame(self, fg_color="transparent")
        sun_frame.grid(row=6, column=0, padx=30, pady=(0, 20), sticky="ew")
        sun_frame.grid_columnconfigure((0, 1), weight=1)

        self._sunrise_label = ctk.CTkLabel(
            sun_frame, text="Sunrise\n--:--", font=("Segoe UI", 12), justify="center"
        )
        self._sunrise_label.grid(row=0, column=0, padx=5)

        self._sunset_label = ctk.CTkLabel(
            sun_frame, text="Sunset\n--:--", font=("Segoe UI", 12), justify="center"
        )
        self._sunset_label.grid(row=0, column=1, padx=5)

    def display(self, weather: WeatherData, unit: str, icon_img: Optional[Image.Image]) -> None:
        self._weather = weather
        self._unit = unit
        symbols = UNIT_SYMBOLS.get(unit, UNIT_SYMBOLS["metric"])
        temp_unit = symbols["temp"]

        if icon_img:
            ctk_img = ctk.CTkImage(icon_img, size=(128, 128))
            self._icon_label.configure(image=ctk_img)
        else:
            self._icon_label.configure(text="[IMG]", font=("Segoe UI", 20))

        temp = convert_temp(weather.temperature, unit)
        feels = convert_temp(weather.feels_like, unit)

        self._temp_label.configure(text=f"{temp:.0f}{temp_unit}")
        self._feels_label.configure(text=f"Feels like {feels:.0f}{temp_unit}")
        self._condition_label.configure(text=weather.condition)
        self._desc_label.configure(text=weather.description)
        self._humidity_label.configure(text=f"Humidity\n{weather.humidity}%")
        self._wind_label.configure(text=f"Wind\n{format_wind(weather.wind_speed, unit)}")
        self._pressure_label.configure(text=f"Pressure\n{weather.pressure} hPa")
        self._visibility_label.configure(text=f"Visibility\n{weather.visibility_km}")
        self._sunrise_label.configure(text=f"Sunrise\n{weather.sunrise_time}")
        self._sunset_label.configure(text=f"Sunset\n{weather.sunset_time}")

        start, end = map_weather_gradient(weather.icon)
        self._apply_gradient(start, end)

    def _apply_gradient(self, start: str, end: str) -> None:
        try:
            self.configure(fg_color=f"#{start.lstrip('#')}", )
        except Exception:
            pass

    def show_loading(self) -> None:
        self._temp_label.configure(text="---")
        self._feels_label.configure(text="Feels like ---")
        self._condition_label.configure(text="Loading...")
        self._desc_label.configure(text="")
        self._icon_label.configure(text="", image=None)
        self._humidity_label.configure(text="Humidity\n--%")
        self._wind_label.configure(text="Wind\n-- m/s")
        self._pressure_label.configure(text="Pressure\n-- hPa")
        self._visibility_label.configure(text="Visibility\n-- km")
        self._sunrise_label.configure(text="Sunrise\n--:--")
        self._sunset_label.configure(text="Sunset\n--:--")

    def show_error(self, message: str) -> None:
        self._temp_label.configure(text="--°")
        self._condition_label.configure(text=message)
        self._desc_label.configure(text="")
        self._icon_label.configure(text="(!)", font=("Segoe UI", 20))
        self._feels_label.configure(text="")
        self._humidity_label.configure(text="Humidity\n--%")
        self._wind_label.configure(text="Wind\n-- m/s")
        self._pressure_label.configure(text="Pressure\n-- hPa")
        self._visibility_label.configure(text="Visibility\n-- km")
        self._sunrise_label.configure(text="Sunrise\n--:--")
        self._sunset_label.configure(text="Sunset\n--:--")
