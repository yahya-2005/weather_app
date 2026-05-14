"""Main application window orchestrating all UI components."""

from __future__ import annotations

import threading
import time
import traceback
from typing import Optional

import customtkinter as ctk
from PIL import Image

from src.api import WeatherAPIClient
from src.config import settings
from src.models import ForecastData, WeatherData
from src.storage import SettingsManager
from ui.forecast_card import ForecastPanel
from ui.search_bar import SearchBar
from ui.settings_panel import SettingsPanel
from ui.weather_card import WeatherCard


class MainWindow:
    """Top-level window that wires up the search bar, weather card,
    forecast panel, and settings sidebar."""

    def __init__(self) -> None:
        self._settings_mgr = SettingsManager()
        self._client = WeatherAPIClient()

        self._unit: str = self._settings_mgr.unit
        self._last_city: str = self._settings_mgr.last_city

        self._build_window()
        self._build_layout()

        self._auto_refresh_id: Optional[str] = None

        ctk.set_appearance_mode(self._settings_mgr.theme)
        self._apply_theme(self._settings_mgr.theme)

        self.root.report_callback_exception = self._on_tcl_error

        if self._last_city:
            self.search_bar.set_text(self._last_city)
            self._fetch_weather(self._last_city)

    def _on_tcl_error(self, exc: type, val: object, tb: object) -> None:
        traceback.print_exception(exc, val, tb)

    # ── Window setup ──────────────────────────────────────────────

    def _build_window(self) -> None:
        self.root = ctk.CTk()
        self.root.title(settings.APP_NAME)
        self.root.geometry(settings.APP_GEOMETRY)
        self.root.minsize(settings.APP_MIN_WIDTH, settings.APP_MIN_HEIGHT)
        self.root.configure(fg_color="#1a1a2e")

    def _build_layout(self) -> None:
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=0)
        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=0)
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_rowconfigure(3, weight=0)

        # Search bar
        self.search_bar = SearchBar(
            self.root,
            on_search=self._on_search,
            recent_searches=self._settings_mgr.recent_searches,
        )
        self.search_bar.grid(row=0, column=0, columnspan=2, sticky="ew")

        # Main weather card
        card_container = ctk.CTkFrame(self.root, fg_color="transparent")
        card_container.grid(row=1, column=0, padx=40, pady=(5, 15), sticky="nsew")
        card_container.grid_columnconfigure(0, weight=1)
        card_container.grid_rowconfigure(0, weight=1)

        self.weather_card = WeatherCard(
            card_container,
            corner_radius=24,
        )
        self.weather_card.grid(row=0, column=0, sticky="nsew")

        self._loading_label = ctk.CTkLabel(
            self.weather_card,
            text="",
            font=("Segoe UI", 13),
        )
        self._loading_label.grid(row=7, column=0, pady=(0, 10))

        self._last_updated_label = ctk.CTkLabel(
            self.root,
            text="",
            font=("Segoe UI", 11),
        )
        self._last_updated_label.grid(row=4, column=0, padx=40, pady=(0, 8), sticky="w")

        # Forecast panel
        self.forecast_panel = ForecastPanel(
            self.root,
            corner_radius=20,
        )
        self.forecast_panel.grid(row=2, column=0, padx=40, pady=(0, 20), sticky="ew")

        # Settings sidebar
        self.settings_panel = SettingsPanel(
            self.root,
            settings_manager=self._settings_mgr,
            on_theme_change=self._apply_theme,
            on_unit_change=self._on_unit_changed,
            width=240,
            corner_radius=20,
        )
        self.settings_panel.grid(row=1, column=1, rowspan=3, padx=(0, 20), pady=(5, 20), sticky="ns")

    # ── Search handler ────────────────────────────────────────────

    def _on_search(self, city: str) -> None:
        self._settings_mgr.add_recent_search(city)
        self._settings_mgr.last_city = city
        self.search_bar.update_recent(self._settings_mgr.recent_searches)
        self.settings_panel.update_recent_searches(self._settings_mgr.recent_searches)
        self._fetch_weather(city)

    def _fetch_weather(self, city: str) -> None:
        self.weather_card.show_loading()
        self.forecast_panel.clear()
        self._loading_label.configure(text="Fetching weather data...")

        threading.Thread(
            target=self._fetch_worker,
            args=(city,),
            daemon=True,
        ).start()

    def _fetch_worker(self, city: str) -> None:
        try:
            current = self._client.get_current_weather(city, self._unit)
            forecast = self._client.get_forecast(city, self._unit)

            icon = self._client.fetch_icon(current.icon, 128)

            daily = forecast.daily_summary()
            icon_map: dict[str, Image.Image] = {}
            for item in daily:
                if item.icon not in icon_map:
                    img = self._client.fetch_icon(item.icon, 48)
                    if img:
                        icon_map[item.icon] = img

            self.root.after(
                0,
                lambda c=current, f=daily, i=icon, im=icon_map: self._safe_data_ready(c, f, i, im),
            )
        except Exception as exc:
            err_msg = str(exc)
            self.root.after(0, lambda m=err_msg: self._safe_fetch_error(m))

    def _safe_data_ready(
        self,
        current: WeatherData,
        daily: list,
        icon: Optional[Image.Image],
        icon_map: dict[str, Image.Image],
    ) -> None:
        try:
            self._on_data_ready(current, daily, icon, icon_map)
        except Exception as exc:
            traceback.print_exc()
            self._on_fetch_error(str(exc))

    def _safe_fetch_error(self, message: str) -> None:
        try:
            self._on_fetch_error(message)
        except Exception as exc:
            traceback.print_exc()

    def _on_data_ready(
        self,
        current: WeatherData,
        daily: list,
        icon: Optional[Image.Image],
        icon_map: dict[str, Image.Image],
    ) -> None:
        self._loading_label.configure(text="")
        self._last_updated_label.configure(
            text=f"Last updated: {time.strftime('%H:%M:%S')}"
        )

        self.weather_card.display(current, self._unit, icon)
        self.forecast_panel.display(daily, self._unit, icon_map)

        self._schedule_auto_refresh()

    def _on_fetch_error(self, message: str) -> None:
        self._loading_label.configure(text="")
        if "404" in message or "not found" in message.lower():
            self.weather_card.show_error("City not found. Try another name.")
        elif "ConnectionError" in message or "timeout" in message.lower():
            self.weather_card.show_error("Network error \u2014 check connection")
        elif "401" in message or "Unauthorized" in message:
            self.weather_card.show_error("Invalid API key")
        elif "429" in message:
            self.weather_card.show_error("Rate limit \u2014 try again later")
        else:
            self.weather_card.show_error("Something went wrong")

        self._schedule_auto_refresh()

    # ── Auto-refresh ──────────────────────────────────────────────

    def _schedule_auto_refresh(self) -> None:
        if self._auto_refresh_id:
            self.root.after_cancel(self._auto_refresh_id)
        self._auto_refresh_id = self.root.after(
            settings.AUTO_REFRESH_INTERVAL,
            self._on_auto_refresh,
        )

    def _on_auto_refresh(self) -> None:
        city = self._settings_mgr.last_city
        if city:
            self._fetch_weather(city)

    # ── Theme / unit handlers ─────────────────────────────────────

    def _apply_theme(self, theme: str) -> None:
        ctk.set_appearance_mode(theme)

    def _on_unit_changed(self, unit: str) -> None:
        self._unit = unit
        city = self._settings_mgr.last_city
        if city:
            self._fetch_weather(city)

    # ── Lifecycle ─────────────────────────────────────────────────

    def run(self) -> None:
        self.root.mainloop()
