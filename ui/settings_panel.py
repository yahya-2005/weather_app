"""Sidebar settings panel for theme, units, and preferences."""

from __future__ import annotations

from typing import Callable, Optional

import customtkinter as ctk

from src.constants import UNIT_SYMBOLS
from src.storage import SettingsManager


class SettingsPanel(ctk.CTkFrame):
    """Slide-out preferences panel with theme toggle, unit switch, etc."""

    def __init__(
        self,
        master: ctk.CTk,
        settings_manager: SettingsManager,
        on_theme_change: Callable[[str], None],
        on_unit_change: Callable[[str], None],
        **kwargs,
    ) -> None:
        super().__init__(master, **kwargs)
        self._settings = settings_manager
        self._on_theme_change = on_theme_change
        self._on_unit_change = on_unit_change

        self._build_ui()

    def _build_ui(self) -> None:
        header = ctk.CTkLabel(
            self,
            text="Settings",
            font=("Segoe UI", 20, "bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, padx=20, pady=(25, 20), sticky="w")

        theme_label = ctk.CTkLabel(
            self, text="Appearance", font=("Segoe UI", 14, "bold"), anchor="w"
        )
        theme_label.grid(row=1, column=0, padx=20, pady=(5, 5), sticky="w")

        self._theme_var = ctk.StringVar(value=self._settings.theme)
        self._theme_switch = ctk.CTkSwitch(
            self,
            text="Dark Mode",
            variable=self._theme_var,
            onvalue="dark",
            offvalue="light",
            command=self._toggle_theme,
            font=("Segoe UI", 13),
            progress_color="#4facfe",
        )
        self._theme_switch.grid(row=2, column=0, padx=20, pady=(0, 15), sticky="w")

        unit_label = ctk.CTkLabel(
            self, text="Temperature Unit", font=("Segoe UI", 14, "bold"), anchor="w"
        )
        unit_label.grid(row=3, column=0, padx=20, pady=(5, 5), sticky="w")

        unit_options = [
            UNIT_SYMBOLS["metric"]["label"],
            UNIT_SYMBOLS["imperial"]["label"],
        ]
        self._unit_var = ctk.StringVar(
            value=UNIT_SYMBOLS.get(self._settings.unit, UNIT_SYMBOLS["metric"])["label"]
        )
        self._unit_menu = ctk.CTkOptionMenu(
            self,
            values=unit_options,
            variable=self._unit_var,
            command=self._on_unit_selected,
            font=("Segoe UI", 13),
            fg_color=("#d0d0d8", "#2a2a3e"),
            button_color="#4facfe",
            button_hover_color="#3b8edf",
            dropdown_font=("Segoe UI", 13),
        )
        self._unit_menu.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")

        recent_label = ctk.CTkLabel(
            self, text="Recent Searches", font=("Segoe UI", 14, "bold"), anchor="w"
        )
        recent_label.grid(row=5, column=0, padx=20, pady=(5, 5), sticky="w")

        self._recent_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._recent_frame.grid(row=6, column=0, padx=20, pady=(0, 20), sticky="ew")
        self._recent_frame.grid_columnconfigure(0, weight=1)

        self._clear_btn = ctk.CTkButton(
            self,
            text="Clear History",
            command=self._clear_history,
            fg_color="transparent",
            text_color=("gray30", "gray60"),
            hover_color=("gray80", "gray20"),
            font=("Segoe UI", 12),
        )
        self._clear_btn.grid(row=7, column=0, padx=20, pady=(0, 20), sticky="w")

        version_label = ctk.CTkLabel(
            self,
            text="WeatherSphere v1.0",
            font=("Segoe UI", 11),
        )
        version_label.grid(row=8, column=0, padx=20, pady=(0, 10), sticky="w")

    def _toggle_theme(self) -> None:
        new_theme = self._theme_var.get()
        self._settings.theme = new_theme
        ctk.set_appearance_mode(new_theme)
        self._on_theme_change(new_theme)

    def _on_unit_selected(self, choice: str) -> None:
        unit = "metric" if "Celsius" in choice else "imperial"
        self._settings.unit = unit
        self._on_unit_change(unit)

    def _clear_history(self) -> None:
        self._settings.set("recent_searches", [])
        for child in self._recent_frame.winfo_children():
            child.destroy()
        self._settings.save()

    def update_recent_searches(self, searches: list[str]) -> None:
        for child in self._recent_frame.winfo_children():
            child.destroy()

        for city in searches[:5]:
            label = ctk.CTkLabel(
                self._recent_frame,
                text=f"• {city}",
                font=("Segoe UI", 12),
                anchor="w",
            )
            label.grid(
                row=len(self._recent_frame.winfo_children()),
                column=0,
                sticky="w",
                pady=1,
            )
