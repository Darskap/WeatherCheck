# WeatherCheck 🌤️

A production-ready Python desktop weather widget with real-time weather tracking, featuring a modern dark-themed UI and city search functionality.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)

## Features

- **Real-time Weather Data** - Fetches current weather from OpenWeatherMap API
- **Temperature Display** - Shows current temperature and "feels like" temperature
- **Wind Information** - Wind speed (km/h) and direction with compass indicator
- **Visual Weather Icons** - Emoji-based weather condition representation
- **City Search** - Search weather for any city worldwide
- **Recent Cities** - Quick access to recently searched cities (up to 5)
- **Auto-Refresh** - Automatically updates weather data every 10 minutes
- **Dark Theme** - Modern, eye-friendly dark UI design
- **Custom Window** - Frameless window with drag support and window controls
- **Always on Top** - Toggle to keep widget above other windows

## Screenshots

```
┌─────────────────────────────┐
│  WeatherCheck        ● ─ × │
├─────────────────────────────┤
│  [Search city...]  🔍 ↻    │
│  Recent: City1 City2 ...   │
├─────────────────────────────┤
│            ☀️               │
│      London, UK             │
│           18°               │
│     Feels like 16°          │
│    Partly Cloudy            │
├─────────────────────────────┤
│  WIND                       │
│  Speed: 12 km/h      ⮕      │
│  Direction: NE (45°)        │
├─────────────────────────────┤
│  DETAILS                    │
│  💧 Humidity: 65%  🌡️ 1013hPa│
│  👁️ 10 km      ☁️ 40%      │
│       🕐 Updated: 14:30     │
└─────────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.8 or higher
- OpenWeatherMap API key

### Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/WeatherCheck.git
   cd WeatherCheck
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API Key:**

   Create a `.env` file in the project root with your API key:
   ```
   OPENWEATHERMAP_API_KEY=your_api_key_here
   ```

   Get a free API key at: https://openweathermap.org/api

   Or rename `.env.example` to `.env` and fill in your key.

5. **Run the application:**
   ```bash
   python main.py
   ```

## Project Structure

```
WeatherCheck/
├── main.py              # Main application entry point
├── config.py            # Configuration and settings
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── SPEC.md              # Project specification
├── .env                 # API key (not committed)
├── .env.example         # Environment template
└── data/                # Data directory
    ├── recent_cities.json
    └── cache.json
```

## Usage

- **Search City**: Enter a city name in the search box and press Enter or click 🔍
- **Refresh**: Click ↻ to manually refresh weather data
- **Recent Cities**: Click on any recent city to quickly view its weather
- **Minimize**: Click ─ to minimize the window
- **Always on Top**: Click 📌 to toggle always-on-top mode
- **Close**: Click × to close the application
- **Move Window**: Click and drag on the title bar to move the window

## Configuration

All configuration is handled in `config.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `DEFAULT_CITY` | London | Default city on startup |
| `REFRESH_INTERVAL` | 600000ms (10 min) | Auto-refresh interval |
| `MAX_RECENT_CITIES` | 5 | Maximum recent cities to store |
| `REQUEST_TIMEOUT` | 10s | API request timeout |

## API Key Security

The API key is stored securely in the `.env` file, which is:
- Loaded at runtime, not hardcoded in the source
- Listed in `.gitignore` to prevent accidental commits
- Can use environment variables as an alternative

## Error Handling

The application handles the following edge cases:
- Invalid city names (shows error message)
- Network connectivity issues (shows connection error)
- API rate limiting (shows appropriate message)
- Empty search input (prompts user)
- Invalid API key configuration

## Technologies Used

- **Python 3.8+** - Programming language
- **Tkinter** - GUI framework (built-in)
- **Requests** - HTTP library for API calls
- **Threading** - Non-blocking API calls
- **JSON** - Data persistence

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Acknowledgments

- [OpenWeatherMap](https://openweathermap.org/) for providing the weather API
- Weather icons based on OpenWeatherMap icon codes

---

Made with ❤️ using Python
