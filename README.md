# WeatherSphere

A production-ready desktop weather application built with Python, featuring a modern glassmorphism UI and real-time weather data from the OpenWeatherMap API.

## Features

### Core
- Search weather by city name
- Current temperature, feels-like, condition, humidity, wind, pressure, visibility
- Sunrise and sunset times displayed
- Dynamic weather icons from OpenWeatherMap
- Error handling for invalid cities, network issues, API errors

### Advanced
- 5-day forecast with daily summaries
- Temperature unit toggle (°C / °F)
- Dark and light theme switch
- Recent search history with quick-select dropdown
- Auto-refresh every 10 minutes
- Settings sidebar with persistent preferences (JSON)
- Loading indicator and smooth updates
- Weather-based gradient backgrounds
- Keyboard shortcut: Enter to search
- API response caching (10-minute TTL)

## Screenshots

*(Add screenshots here)*

## Installation

### Prerequisites
- Python 3.12+
- An OpenWeatherMap API key (provided in `.env`)

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/weathersphere.git
   cd weathersphere
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. The `.env` file already contains the API key. To use your own:
   ```bash
   OPENWEATHER_API_KEY=your_key_here
   ```

4. Run the application:
   ```bash
   python app.py
   ```

## Usage

1. Type a city name in the search bar and press Enter or click the search button.
2. Current weather is displayed in the centre card.
3. 5-day forecast appears below.
4. Use the settings panel on the right to toggle dark/light mode or switch units.

## Project Structure

```
weathersphere/
│── app.py                     # Application entry point
│── requirements.txt           # Python dependencies
│── README.md                  # This file
│── .env                       # Environment variables (API key)
│── .gitignore                 # Git ignore rules
│
├── assets/
│   ├── icons/                 # Weather icons (downloaded at runtime)
│   └── images/                # Static images
│
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration from .env
│   ├── constants.py           # Shared constants, themes, gradients
│   ├── models.py              # WeatherData, ForecastItem, ForecastData
│   ├── api.py                 # WeatherAPIClient with caching
│   ├── utils.py               # Helper functions
│   └── storage.py             # SettingsManager (JSON persistence)
│
└── ui/
    ├── __init__.py
    ├── main_window.py          # MainWindow orchestrator
    ├── search_bar.py           # Animated search bar widget
    ├── weather_card.py         # Current weather display card
    ├── forecast_card.py        # Daily forecast cards
    └── settings_panel.py       # Settings sidebar
```

## Technologies

| Technology | Purpose |
|---|---|
| Python 3.12+ | Runtime |
| CustomTkinter | Modern UI framework |
| Requests | HTTP client for API calls |
| python-dotenv | Environment variable management |
| Pillow | Image loading and processing |
| OpenWeatherMap API | Weather data source |

## Architecture

- **Object-Oriented**: Every component is a class with single responsibility.
- **Separation of Concerns**: Business logic (`src/`) is fully decoupled from presentation (`ui/`).
- **Type Hints**: All functions and methods include full type annotations.
- **Caching**: API responses are cached for 10 minutes to reduce network calls.
- **Threading**: API calls run on a background thread to keep the UI responsive.
- **Persistence**: User preferences (theme, unit, recent searches) are saved to `~/.weather_app_preferences.json`.

## Future Improvements

- Geocoding autocomplete suggestions
- Weather alerts and notifications
- Radar maps integration
- Multi-city bookmarks
- Custom wallpaper backgrounds
- System tray / minimised mode
- Additional weather data (UV index, air quality)
- Unit and integration tests

## License

MIT
