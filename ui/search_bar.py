"""Animated search bar widget with autocomplete dropdown."""

from __future__ import annotations

from typing import Callable, Optional

import customtkinter as ctk
from PIL import Image

from src.utils import sanitise_city_name


class SearchBar(ctk.CTkFrame):
    """Glassmorphism search bar with search button and recent-searches list."""

    def __init__(
        self,
        master: ctk.CTk,
        on_search: Callable[[str], None],
        recent_searches: Optional[list[str]] = None,
        **kwargs,
    ) -> None:
        super().__init__(master, **kwargs)
        self.on_search = on_search
        self._recent: list[str] = recent_searches or []

        self._search_icon: Optional[ctk.CTkImage] = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.grid(row=0, column=0, padx=40, pady=(20, 10), sticky="ew")
        container.grid_columnconfigure(0, weight=1)

        self.entry_var = ctk.StringVar()
        self.entry = ctk.CTkEntry(
            container,
            placeholder_text="Search for a city...",
            textvariable=self.entry_var,
            height=48,
            corner_radius=24,
            font=("Segoe UI", 15),
            border_width=0,
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.entry.bind("<Return>", lambda _: self._trigger_search())
        self.entry.bind("<FocusIn>", lambda _: self._on_focus_in())

        search_img = ctk.CTkImage(
            light_image=Image.new("RGBA", (24, 24), (79, 172, 254, 255)),
            dark_image=Image.new("RGBA", (24, 24), (79, 172, 254, 255)),
            size=(24, 24),
        )

        self.search_btn = ctk.CTkButton(
            container,
            text="",
            image=search_img,
            width=48,
            height=48,
            corner_radius=24,
            fg_color="#4facfe",
            hover_color="#3b8edf",
            command=self._trigger_search,
        )
        self.search_btn.grid(row=0, column=1)

        self._dropdown_frame: Optional[ctk.CTkFrame] = None

    def _trigger_search(self) -> None:
        city = self.entry_var.get()
        try:
            city = sanitise_city_name(city)
        except ValueError:
            return
        self._hide_dropdown()
        self.on_search(city)

    def _on_focus_in(self) -> None:
        if self._recent:
            self._show_dropdown()

    def _show_dropdown(self) -> None:
        self._hide_dropdown()
        self._dropdown_frame = ctk.CTkFrame(
            self, fg_color=("gray95", "gray15"), corner_radius=12
        )
        self._dropdown_frame.grid(
            row=1, column=0, padx=40, sticky="ew"
        )
        self._dropdown_frame.grid_columnconfigure(0, weight=1)

        for city in self._recent[:5]:
            btn = ctk.CTkButton(
                self._dropdown_frame,
                text=city,
                anchor="w",
                fg_color="transparent",
                hover_color=("gray85", "gray25"),
                command=lambda c=city: self._select_recent(c),
            )
            btn.grid(row=len(self._dropdown_frame.winfo_children()), column=0, sticky="ew")

    def _hide_dropdown(self) -> None:
        if self._dropdown_frame is not None:
            self._dropdown_frame.destroy()
            self._dropdown_frame = None

    def _select_recent(self, city: str) -> None:
        self.entry_var.set(city)
        self._hide_dropdown()
        self.on_search(city)

    def update_recent(self, searches: list[str]) -> None:
        self._recent = searches

    def set_text(self, text: str) -> None:
        self.entry_var.set(text)
