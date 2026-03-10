"""
Configuration module for WeatherCheck application.
Handles loading API keys and settings from environment variables.
"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """Configuration class for managing application settings."""

    # Base paths
    BASE_DIR = Path(__file__).parent.resolve()
    DATA_DIR = BASE_DIR / "data"
    CACHE_FILE = DATA_DIR / "cache.json"
    RECENT_CITIES_FILE = DATA_DIR / "recent_cities.json"

    # Ensure data directory exists
    DATA_DIR.mkdir(exist_ok=True)

    # API Configuration
    _api_key: Optional[str] = None

    # OpenWeatherMap API
    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    # Default settings
    DEFAULT_CITY = "London"
    DEFAULT_UNITS = "metric"  # metric (Celsius) or imperial (Fahrenheit)

    # Auto-refresh interval in milliseconds (10 minutes)
    REFRESH_INTERVAL = 600000  # 10 * 60 * 1000

    # Recent cities limit
    MAX_RECENT_CITIES = 5

    # Request timeout
    REQUEST_TIMEOUT = 10  # seconds

    @classmethod
    def get_api_key(cls) -> str:
        """
        Get API key from environment variable.
        Falls back to reading from .env file if python-dotenv is available.

        Returns:
            str: The OpenWeatherMap API key

        Raises:
            ValueError: If API key is not found
        """
        if cls._api_key:
            return cls._api_key

        # Try to get from environment variable first
        cls._api_key = os.environ.get("OPENWEATHERMAP_API_KEY")

        if cls._api_key:
            return cls._api_key

        # Try to load from .env file
        try:
            from dotenv import load_dotenv
            env_file = cls.BASE_DIR / ".env"
            if env_file.exists():
                load_dotenv(env_file)
                cls._api_key = os.environ.get("OPENWEATHERMAP_API_KEY")
                if cls._api_key:
                    return cls._api_key
        except ImportError:
            pass

        # Try direct .env file reading
        env_file = cls.BASE_DIR / ".env"
        if env_file.exists():
            with open(env_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("OPENWEATHERMAP_API_KEY="):
                        cls._api_key = line.split("=", 1)[1].strip()
                        if cls._api_key:
                            return cls._api_key

        raise ValueError(
            "API key not found. Please set the OPENWEATHERMAP_API_KEY "
            "environment variable or create a .env file with your API key. "
            "Get a free API key at: https://openweathermap.org/api"
        )

    @classmethod
    def set_api_key(cls, api_key: str) -> None:
        """Set API key programmatically."""
        cls._api_key = api_key


# Color theme configuration
class Colors:
    """Color theme constants for the dark UI."""

    # Primary colors
    BG_PRIMARY = "#1a1a2e"      # Deep Charcoal
    BG_SECONDARY = "#16213e"    # Dark Navy
    ACCENT = "#0f3460"          # Electric Blue
    HIGHLIGHT = "#00d9ff"       # Cyan Glow

    # Text colors
    TEXT_PRIMARY = "#ffffff"    # Pure White
    TEXT_SECONDARY = "#a0a0a0"  # Silver Gray

    # Status colors
    SUCCESS = "#00c853"         # Emerald Green
    WARNING = "#ffab00"         # Amber
    ERROR = "#ff5252"           # Coral Red

    # Card background (semi-transparent)
    CARD_BG = "rgba(15, 52, 96, 0.3)"


# Countries grouped by region
COUNTRIES_BY_REGION = {
    "Europe": {
        "en": ["Austria", "Belgium", "Bulgaria", "Croatia", "Czech Republic", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Netherlands", "Norway", "Poland", "Portugal", "Romania", "Russia", "Serbia", "Slovakia", "Slovenia", "Spain", "Sweden", "Switzerland", "Ukraine", "United Kingdom"],
        "ru": ["Австрия", "Бельгия", "Болгария", "Хорватия", "Чехия", "Дания", "Эстония", "Финляндия", "Франция", "Германия", "Греция", "Венгрия", "Исландия", "Ирландия", "Италия", "Латвия", "Литва", "Люксембург", "Нидерланды", "Норвегия", "Польша", "Португалия", "Румыния", "Россия", "Сербия", "Словакия", "Словения", "Испания", "Швеция", "Швейцария", "Украина", "Великобритания"]
    },
    "Asia": {
        "en": ["Armenia", "Azerbaijan", "Bahrain", "Bangladesh", "Bhutan", "Cambodia", "China", "Georgia", "India", "Indonesia", "Iran", "Iraq", "Israel", "Japan", "Jordan", "Kazakhstan", "Kuwait", "Kyrgyzstan", "Laos", "Lebanon", "Malaysia", "Maldives", "Mongolia", "Myanmar", "Nepal", "North Korea", "Oman", "Pakistan", "Palestine", "Philippines", "Qatar", "Saudi Arabia", "Singapore", "South Korea", "Sri Lanka", "Syria", "Taiwan", "Tajikistan", "Thailand", "Timor-Leste", "Turkey", "Turkmenistan", "United Arab Emirates", "Uzbekistan", "Vietnam", "Yemen"],
        "ru": ["Армения", "Азербайджан", "Бахрейн", "Бангладеш", "Бутан", "Камбоджа", "Китай", "Грузия", "Индия", "Индонезия", "Иран", "Ирак", "Израиль", "Япония", "Иордания", "Казахстан", "Кувейт", "Кыргызстан", "Лаос", "Ливан", "Малайзия", "Мальдивы", "Монголия", "Мьянма", "Непал", "Северная Корея", "Оман", "Пакистан", "Палестина", "Филиппины", "Катар", "Саудовская Аравия", "Сингапур", "Южная Корея", "Шри-Ланка", "Сирия", "Тайвань", "Таджикистан", "Таиланд", "Тимор-Лесте", "Турция", "Туркменистан", "Объединенные Арабские Эмираты", "Узбекистан", "Вьетнам", "Йемен"]
    },
    "North America": {
        "en": ["Antigua and Barbuda", "Bahamas", "Barbados", "Belize", "Canada", "Costa Rica", "Cuba", "Dominica", "Dominican Republic", "El Salvador", "Grenada", "Guatemala", "Haiti", "Honduras", "Jamaica", "Mexico", "Nicaragua", "Panama", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Trinidad and Tobago", "United States"],
        "ru": ["Антигуа и Барбуда", "Багамы", "Барбадос", "Белиз", "Канада", "Коста-Рика", "Куба", "Доминика", "Доминиканская Республика", "Сальвадор", "Гренада", "Гватемала", "Гаити", "Гондурас", "Ямайка", "Мексика", "Никарагуа", "Панама", "Сент-Китс и Невис", "Сент-Люсия", "Сент-Винсент и Гренадины", "Тринидад и Тобаго", "США"]
    },
    "South America": {
        "en": ["Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Ecuador", "Guyana", "Paraguay", "Peru", "Suriname", "Uruguay", "Venezuela"],
        "ru": ["Аргентина", "Боливия", "Бразилия", "Чили", "Колумбия", "Эквадор", "Гайана", "Парагвай", "Перу", "Суринам", "Уругвай", "Венесуэла"]
    },
    "Africa": {
        "en": ["Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi", "Cameroon", "Cape Verde", "Central African Republic", "Chad", "Comoros", "Democratic Republic of the Congo", "Republic of the Congo", "Cote d'Ivoire", "Djibouti", "Egypt", "Equatorial Guinea", "Eritrea", "Eswatini", "Ethiopia", "Gabon", "Gambia", "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho", "Liberia", "Libya", "Madagascar", "Malawi", "Mali", "Mauritania", "Mauritius", "Morocco", "Mozambique", "Namibia", "Niger", "Nigeria", "Rwanda", "Sao Tome and Principe", "Senegal", "Seychelles", "Sierra Leone", "Somalia", "South Africa", "South Sudan", "Sudan", "Tanzania", "Togo", "Tunisia", "Uganda", "Zambia", "Zimbabwe"],
        "ru": ["Алжир", "Ангола", "Бенин", "Ботсвана", "Буркина-Фасо", "Бурунди", "Камерун", "Кабо-Верде", "Центральноафриканская Республика", "Чад", "Коморы", "Демократическая Республика Конго", "Республика Конго", "Кот-д'Ивуар", "Джибути", "Египет", "Экваториальная Гвинея", "Эритрея", "Эсватини", "Эфиопия", "Габон", "Гамбия", "Гана", "Гвинея", "Гвинея-Бисау", "Кения", "Лесото", "Либерия", "Ливия", "Мадагаскар", "Малави", "Мали", "Мавритания", "Маврикий", "Марокко", "Мозамбик", "Намибия", "Нигерия", "Нигер", "Руанда", "Сан-Томе и Принсипи", "Сенегал", "Сейшелы", "Сьерра-Леоне", "Сомали", "Южная Африка", "Южный Судан", "Судан", "Танзания", "Того", "Тунис", "Уганда", "Замбия", "Зимбабве"]
    },
    "Oceania": {
        "en": ["Australia", "Fiji", "Kiribati", "Marshall Islands", "Micronesia", "Nauru", "New Zealand", "Palau", "Papua New Guinea", "Samoa", "Solomon Islands", "Tonga", "Tuvalu", "Vanuatu"],
        "ru": ["Австралия", "Фиджи", "Кирибати", "Маршалловы Острова", "Микронезия", "Науру", "Новая Зеландия", "Палау", "Папуа — Новая Гвинея", "Самоа", "Соломоновы Острова", "Тонга", "Тувалу", "Вануату"]
    }
}

# All countries as flat list for search
ALL_COUNTRIES = {
    "en": ["Austria", "Belgium", "Bulgaria", "Croatia", "Czech Republic", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Netherlands", "Norway", "Poland", "Portugal", "Romania", "Russia", "Serbia", "Slovakia", "Slovenia", "Spain", "Sweden", "Switzerland", "Ukraine", "United Kingdom", "Armenia", "Azerbaijan", "Bahrain", "Bangladesh", "Bhutan", "Cambodia", "China", "Georgia", "India", "Indonesia", "Iran", "Iraq", "Israel", "Japan", "Jordan", "Kazakhstan", "Kuwait", "Kyrgyzstan", "Laos", "Lebanon", "Malaysia", "Maldives", "Mongolia", "Myanmar", "Nepal", "North Korea", "Oman", "Pakistan", "Palestine", "Philippines", "Qatar", "Saudi Arabia", "Singapore", "South Korea", "Sri Lanka", "Syria", "Taiwan", "Tajikistan", "Thailand", "Timor-Leste", "Turkey", "Turkmenistan", "United Arab Emirates", "Uzbekistan", "Vietnam", "Yemen", "Antigua and Barbuda", "Bahamas", "Barbados", "Belize", "Canada", "Costa Rica", "Cuba", "Dominica", "Dominican Republic", "El Salvador", "Grenada", "Guatemala", "Haiti", "Honduras", "Jamaica", "Mexico", "Nicaragua", "Panama", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Trinidad and Tobago", "United States", "Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Ecuador", "Guyana", "Paraguay", "Peru", "Suriname", "Uruguay", "Venezuela", "Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi", "Cameroon", "Cape Verde", "Central African Republic", "Chad", "Comoros", "Democratic Republic of the Congo", "Republic of the Congo", "Cote d'Ivoire", "Djibouti", "Egypt", "Equatorial Guinea", "Eritrea", "Eswatini", "Ethiopia", "Gabon", "Gambia", "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho", "Liberia", "Libya", "Madagascar", "Malawi", "Mali", "Mauritania", "Mauritius", "Morocco", "Mozambique", "Namibia", "Niger", "Nigeria", "Rwanda", "Sao Tome and Principe", "Senegal", "Seychelles", "Sierra Leone", "Somalia", "South Africa", "South Sudan", "Sudan", "Tanzania", "Togo", "Tunisia", "Uganda", "Zambia", "Zimbabwe", "Australia", "Fiji", "Kiribati", "Marshall Islands", "Micronesia", "Nauru", "New Zealand", "Palau", "Papua New Guinea", "Samoa", "Solomon Islands", "Tonga", "Tuvalu", "Vanuatu"],
    "ru": ["Австрия", "Бельгия", "Болгария", "Хорватия", "Чехия", "Дания", "Эстония", "Финляндия", "Франция", "Германия", "Греция", "Венгрия", "Исландия", "Ирландия", "Италия", "Латвия", "Литва", "Люксембург", "Нидерланды", "Норвегия", "Польша", "Португалия", "Румыния", "Россия", "Сербия", "Словакия", "Словения", "Испания", "Швеция", "Швейцария", "Украина", "Великобритания", "Армения", "Азербайджан", "Бахрейн", "Бангладеш", "Бутан", "Камбоджа", "Китай", "Грузия", "Индия", "Индонезия", "Иран", "Ирак", "Израиль", "Япония", "Иордания", "Казахстан", "Кувейт", "Кыргызстан", "Лаос", "Ливан", "Малайзия", "Мальдивы", "Монголия", "Мьянма", "Непал", "Северная Корея", "Оман", "Пакистан", "Палестина", "Филиппины", "Катар", "Саудовская Аравия", "Сингапур", "Южная Корея", "Шри-Ланка", "Сирия", "Тайвань", "Таджикистан", "Таиланд", "Тимор-Лесте", "Турция", "Туркменистан", "Объединенные Арабские Эмираты", "Узбекистан", "Вьетнам", "Йемен", "Антигуа и Барбуда", "Багамы", "Барбадос", "Белиз", "Канада", "Коста-Рика", "Куба", "Доминика", "Доминиканская Республика", "Сальвадор", "Гренада", "Гватемала", "Гаити", "Гондурас", "Ямайка", "Мексика", "Никарагуа", "Панама", "Сент-Китс и Невис", "Сент-Люсия", "Сент-Винсент и Гренадины", "Тринидад и Тобаго", "США", "Аргентина", "Боливия", "Бразилия", "Чили", "Колумбия", "Эквадор", "Гайана", "Парагвай", "Перу", "Суринам", "Уругвай", "Венесуэла", "Алжир", "Ангола", "Бенин", "Ботсвана", "Буркина-Фасо", "Бурунди", "Камерун", "Кабо-Верде", "Центральноафриканская Республика", "Чад", "Коморы", "Демократическая Республика Конго", "Республика Конго", "Кот-д'Ивуар", "Джибути", "Египет", "Экваториальная Гвинея", "Эритрея", "Эсватини", "Эфиопия", "Габон", "Гамбия", "Гана", "Гвинея", "Гвинея-Бисау", "Кения", "Лесото", "Либерия", "Ливия", "Мадагаскар", "Малави", "Мали", "Мавритания", "Маврикий", "Марокко", "Мозамбик", "Намибия", "Нигерия", "Нигер", "Руанда", "Сан-Томе и Принсипи", "Сенегал", "Сейшелы", "Сьерра-Леоне", "Сомали", "Южная Африка", "Южный Судан", "Судан", "Танзания", "Того", "Тунис", "Уганда", "Замбия", "Зимбабве", "Австралия", "Фиджи", "Кирибати", "Маршалловы Острова", "Микронезия", "Науру", "Новая Зеландия", "Палау", "Папуа — Новая Гвинея", "Самоа", "Соломоновы Острова", "Тонга", "Тувалу", "Вануату"]
}

# Region names for display
REGION_NAMES = {
    "en": {
        "Europe": "Europe",
        "Asia": "Asia",
        "North America": "North America",
        "South America": "South America",
        "Africa": "Africa",
        "Oceania": "Oceania"
    },
    "ru": {
        "Europe": "Европа",
        "Asia": "Азия",
        "North America": "Северная Америка",
        "South America": "Южная Америка",
        "Africa": "Африка",
        "Oceania": "Океания"
    }
}
