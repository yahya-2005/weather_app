"""Entry point for the WeatherSphere desktop application."""

from __future__ import annotations

import sys
from pathlib import Path

import customtkinter as ctk

from src.config import settings
from ui.main_window import MainWindow


def main() -> None:
    """Validate configuration, initialise the UI, and start the event loop."""
    try:
        settings.validate()
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()
