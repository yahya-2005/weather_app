"""Forecast card components for daily and hourly predictions."""

from __future__ import annotations

from typing import Optional

import customtkinter as ctk
from PIL import Image

from src.constants import UNIT_SYMBOLS
from src.models import ForecastItem
from src.utils import convert_temp


class ForecastCard(ctk.CTkFrame):
    """A single card showing one day / time-period of forecast data."""

    def __init__(self, master: ctk.CTk, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        self._day_label = ctk.CTkLabel(
            self, text="---", font=("Segoe UI", 13, "bold")
        )
        self._day_label.grid(row=0, column=0, pady=(10, 2))

        self._date_label = ctk.CTkLabel(
            self, text="--/--", font=("Segoe UI", 11)
        )
        self._date_label.grid(row=1, column=0)

        self._icon_label = ctk.CTkLabel(self, text="", width=48, height=48)
        self._icon_label.grid(row=2, column=0, pady=4)

        self._temp_high = ctk.CTkLabel(
            self, text="--°", font=("Segoe UI", 18, "bold")
        )
        self._temp_high.grid(row=3, column=0)

        self._temp_low = ctk.CTkLabel(
            self, text="--°", font=("Segoe UI", 12)
        )
        self._temp_low.grid(row=4, column=0)

        self._condition_label = ctk.CTkLabel(
            self, text="---", font=("Segoe UI", 11)
        )
        self._condition_label.grid(row=5, column=0, pady=(0, 10))

    def display(
        self,
        item: ForecastItem,
        unit: str,
        icon_img: Optional[Image.Image] = None,
        show_date: bool = True,
    ) -> None:
        symbols = UNIT_SYMBOLS.get(unit, UNIT_SYMBOLS["metric"])
        temp_unit = symbols["temp"]

        if show_date:
            self._day_label.configure(text=item.day_name)
            self._date_label.configure(text=item.date_str)
        else:
            self._day_label.configure(text=item.time)
            self._date_label.configure(text="")

        if icon_img:
            ctk_img = ctk.CTkImage(icon_img, size=(48, 48))
            self._icon_label.configure(image=ctk_img)
        else:
            self._icon_label.configure(text="--", font=("Segoe UI", 18))

        high = convert_temp(item.temp_max, unit)
        low = convert_temp(item.temp_min, unit)
        self._temp_high.configure(text=f"{high:.0f}{temp_unit}")
        self._temp_low.configure(text=f"{low:.0f}{temp_unit}")
        self._condition_label.configure(text=item.condition)


class ForecastPanel(ctk.CTkFrame):
    """Container that holds multiple ``ForecastCard``\s in a row."""

    def __init__(self, master: ctk.CTk, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self._cards: list[ForecastCard] = []
        self._build_ui()

    def _build_ui(self) -> None:
        self._title = ctk.CTkLabel(
            self,
            text="5-Day Forecast",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
        )
        self._title.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")

        self._cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._cards_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")

        for i in range(5):
            card = ForecastCard(
                self._cards_frame,
                width=180,
                height=220,
                corner_radius=16,
            )
            card.grid(row=0, column=i, padx=6, sticky="n")
            self._cards.append(card)

    def display(
        self,
        items: list[ForecastItem],
        unit: str,
        icon_map: dict[str, Image.Image],
    ) -> None:
        for idx, item in enumerate(items):
            if idx >= len(self._cards):
                break
            icon_img = icon_map.get(item.icon)
            self._cards[idx].display(item, unit, icon_img)

    def clear(self) -> None:
        for card in self._cards:
            card._day_label.configure(text="---")
            card._date_label.configure(text="--/--")
            card._temp_high.configure(text="--°")
            card._temp_low.configure(text="--°")
            card._condition_label.configure(text="---")
            card._icon_label.configure(image=None, text="--", font=("Segoe UI", 18))
