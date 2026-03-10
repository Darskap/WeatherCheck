"""
WeatherCheck - Real-time Weather Widget
A dark-themed weather widget with city search and real-time tracking.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime
from threading import Thread
from typing import Optional, Dict, Any, List
import math

from config import Config, Colors, COUNTRIES_BY_REGION, ALL_COUNTRIES, REGION_NAMES


# Language translations
TRANSLATIONS = {
    "en": {
        "search_placeholder": "Enter city name...",
        "recent": "Recent",
        "no_recent": "No recent cities",
        "wind": "WIND",
        "details": "DETAILS",
        "feels_like": "Feels like",
        "speed": "Speed",
        "direction": "Direction",
        "humidity": "Humidity",
        "pressure": "Pressure",
        "visibility": "Visibility",
        "clouds": "Clouds",
        "updated": "Updated",
        "aqi": "AQI",
        "precipitation": "Precipitation",
        "rain": "Rain",
        "snow": "Snow",
        "good": "Good",
        "moderate": "Moderate",
        "unhealthy_sensitive": "Unhealthy for Sensitive",
        "unhealthy": "Unhealthy",
        "very_unhealthy": "Very Unhealthy",
        "hazardous": "Hazardous",
        "select_country": "Select country (optional)",
        "search_by_city": "Search by city only",
        "regions": "Regions",
        "all_countries": "All Countries",
        "no_country": "No country",
        "fetching": "Fetching weather data...",
        "error": "Error",
        "input_required": "Input Required",
        "enter_city": "Please enter a city name.",
        "city_not_found": "City not found.",
    },
    "ru": {
        "search_placeholder": "Введите город...",
        "recent": "Недавние",
        "no_recent": "Нет недавних",
        "wind": "ВЕТЕР",
        "details": "ПОДРОБНОСТИ",
        "feels_like": "Ощущается как",
        "speed": "Скорость",
        "direction": "Направление",
        "humidity": "Влажность",
        "pressure": "Давление",
        "visibility": "Видимость",
        "clouds": "Облачность",
        "updated": "Обновлено",
        "aqi": "ИКАВ",
        "precipitation": "Осадки",
        "rain": "Дождь",
        "snow": "Снег",
        "good": "Хорошее",
        "moderate": "Умеренное",
        "unhealthy_sensitive": "Вредное для чувствительных",
        "unhealthy": "Вредное",
        "very_unhealthy": "Очень вредное",
        "hazardous": "Опасное",
        "select_country": "Выберите страну (необязательно)",
        "search_by_city": "Поиск только по городу",
        "regions": "Регионы",
        "all_countries": "Все страны",
        "no_country": "Без страны",
        "fetching": "Загрузка...",
        "error": "Ошибка",
        "input_required": "Введите город",
        "enter_city": "Введите название города.",
        "city_not_found": "Город не найден.",
    },
}


class LanguageManager:
    def __init__(self):
        self.current_language = "en"

    def set_language(self, lang: str):
        if lang in TRANSLATIONS:
            self.current_language = lang

    def t(self, key: str) -> str:
        return TRANSLATIONS[self.current_language].get(key, key)


lang_manager = LanguageManager()


class WeatherData:
    def __init__(self, data: Dict[str, Any], city: str, aqi_data: Optional[Dict[str, Any]] = None):
        self.city_name = data.get('name', city)
        self.country = data.get('sys', {}).get('country', '')
        
        # Coordinates
        self.lat = data.get('coord', {}).get('lat', 0)
        self.lon = data.get('coord', {}).get('lon', 0)

        main = data.get('main', {})
        self.temperature = round(main.get('temp', 0))
        self.feels_like = round(main.get('feels_like', 0))
        self.humidity = main.get('humidity', 0)
        self.pressure = main.get('pressure', 0)

        weather = data.get('weather', [{}])[0]
        self.condition_id = weather.get('id', 0)
        self.description = weather.get('description', 'Unknown').title()
        self.icon_code = weather.get('icon', '01d')

        wind = data.get('wind', {})
        self.wind_speed = round(wind.get('speed', 0) * 3.6, 1)
        self.wind_deg = wind.get('deg', 0)

        visibility = data.get('visibility', 0)
        self.visibility = round(visibility / 1000, 1)

        clouds = data.get('clouds', {})
        self.cloudiness = clouds.get('all', 0)

        # Precipitation probability and type
        self.precipitation_prob = self._estimate_precipitation()
        self.precipitation_type = self._get_precipitation_type()
        
        # AQI data
        self.aqi = None
        self.aqi_label = "N/A"
        if aqi_data and aqi_data.get('list'):
            aqi_list = aqi_data['list'][0]
            self.aqi = aqi_list.get('main', {}).get('aqi', 0)
            self.aqi_label = self._get_aqi_label(self.aqi)

    def _get_aqi_label(self, aqi: int) -> str:
        """Get AQI label based on value."""
        aqi_labels = {
            1: lang_manager.t("good"),
            2: lang_manager.t("moderate"),
            3: lang_manager.t("unhealthy_sensitive"),
            4: lang_manager.t("unhealthy"),
            5: lang_manager.t("very_unhealthy"),
        }
        return aqi_labels.get(aqi, "N/A")

    def _get_precipitation_type(self) -> str:
        """Get precipitation type (rain/snow) based on condition code."""
        code = self.condition_id
        # Rain codes: 2xx, 5xx, 3xx
        if (200 <= code < 300) or (300 <= code < 400) or (500 <= code < 600):
            return lang_manager.t("rain")
        # Snow codes: 6xx
        elif 600 <= code < 700:
            return lang_manager.t("snow")
        return ""

    def _estimate_precipitation(self) -> int:
        code = self.condition_id
        if 200 <= code < 300:
            return 90
        elif 300 <= code < 400:
            return 70
        elif 500 <= code < 600:
            return 80
        elif 600 <= code < 700:
            return 70
        elif 700 <= code < 800:
            return 20
        elif code == 800:
            return 0
        else:
            return 10

    @property
    def full_city_name(self) -> str:
        if self.country:
            return f"{self.city_name}, {self.country}"
        return self.city_name


class WeatherAPI:
    def __init__(self):
        self.base_url = Config.BASE_URL
        self.aqi_url = "https://api.openweathermap.org/data/2.5/air_pollution"
        self.timeout = Config.REQUEST_TIMEOUT

    def get_weather(self, city: str) -> Dict[str, Any]:
        params = {
            'q': city,
            'appid': Config.get_api_key(),
            'units': Config.DEFAULT_UNITS
        }

        response = requests.get(self.base_url, params=params, timeout=self.timeout)
        return self._parse_response(response)
    
    def get_aqi(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """Get air quality index for coordinates."""
        try:
            params = {
                'lat': lat,
                'lon': lon,
                'appid': Config.get_api_key()
            }
            response = requests.get(self.aqi_url, params=params, timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
        except:
            pass
        return None

    def _parse_response(self, response: requests.Response) -> Dict[str, Any]:
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise ValueError("City not found.")
        else:
            raise Exception(f"API error: {response.status_code}")


class RecentCitiesManager:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.cities: List[str] = []
        self.load()

    def load(self) -> None:
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self.cities = json.load(f)
        except:
            self.cities = []

    def save(self) -> None:
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.cities, f, ensure_ascii=False, indent=2)
        except:
            pass

    def add(self, city: str) -> None:
        if city in self.cities:
            self.cities.remove(city)
        self.cities.insert(0, city)
        if len(self.cities) > 5:
            self.cities = self.cities[:5]
        self.save()

    def get_all(self) -> List[str]:
        return self.cities.copy()


class AnimatedCanvas:
    def __init__(self, parent: tk.Widget, width: int = 120, height: int = 100):
        self.canvas = tk.Canvas(parent, width=width, height=height, bg=Colors.BG_SECONDARY, highlightthickness=0)
        self.width = width
        self.height = height
        self.center_x = width // 2
        self.center_y = height // 2
        self.animation_id = None
        self.particles = []
        self.angle = 0

    def pack(self, **kwargs):
        self.canvas.pack(**kwargs)

    def clear(self):
        if self.animation_id:
            self.canvas.after_cancel(self.animation_id)
            self.animation_id = None
        self.canvas.delete("all")
        self.particles = []

    def start_animation(self, icon_code: str):
        self.clear()

        if icon_code.startswith('01'):
            self._animate_sun()
        elif icon_code.startswith('02') or icon_code.startswith('03'):
            self._animate_cloudy()
        elif icon_code.startswith('04'):
            self._animate_overcast()
        elif icon_code.startswith('09') or icon_code.startswith('10'):
            self._animate_rain()
        elif icon_code.startswith('11'):
            self._animate_thunder()
        elif icon_code.startswith('13'):
            self._animate_snow()
        elif icon_code.startswith('50'):
            self._animate_mist()

    def _animate_sun(self):
        import random
        sun_radius = 25

        def draw_frame():
            self.canvas.delete("all")

            phase = (datetime.now().timestamp() % 4) / 4
            alpha = 0.3 + 0.2 * math.sin(phase * 2 * math.pi)
            glow_radius = 40
            for r in range(glow_radius, sun_radius, -2):
                color = f"#{int(255*alpha):02x}{int(217*alpha):02x}{int(255*alpha):02x}"
                self.canvas.create_oval(self.center_x - r, self.center_y - r, self.center_x + r, self.center_y + r, fill=color, outline="")

            for i in range(8):
                angle = (i * 45) + self.angle
                rad = math.radians(angle)
                x1 = self.center_x + sun_radius * math.cos(rad)
                y1 = self.center_y + sun_radius * math.sin(rad)
                x2 = self.center_x + 45 * math.cos(rad)
                y2 = self.center_y + 45 * math.sin(rad)
                self.canvas.create_line(x1, y1, x2, y2, fill=Colors.HIGHLIGHT, width=3, capstyle=tk.ROUND)

            self.canvas.create_oval(self.center_x - sun_radius, self.center_y - sun_radius, self.center_x + sun_radius, self.center_y + sun_radius, fill="#FFD700", outline="")

            self.angle = (self.angle + 1) % 360
            self.animation_id = self.canvas.after(50, draw_frame)

        draw_frame()

    def _animate_cloudy(self):
        import random
        def draw_frame():
            self.canvas.delete("all")
            self.canvas.create_oval(self.center_x - 15, self.center_y - 20, self.center_x + 15, self.center_y + 10, fill="#FFD700", outline="")
            cloud_offset = math.sin(datetime.now().timestamp() * 2) * 3
            self._draw_cloud(self.center_x + 10 + cloud_offset, self.center_y + 15)
            self.animation_id = self.canvas.after(100, draw_frame)
        draw_frame()

    def _animate_overcast(self):
        def draw_frame():
            self.canvas.delete("all")
            offset = math.sin(datetime.now().timestamp()) * 5
            for i in range(3):
                self._draw_cloud(self.center_x - 40 + i * 40 + offset * (i - 1), self.center_y + (i - 1) * 15, dark=True)
            self.animation_id = self.canvas.after(100, draw_frame)
        draw_frame()

    def _animate_rain(self):
        import random
        if not self.particles:
            for _ in range(15):
                self.particles.append({'x': self.center_x + (random.random() - 0.5) * 80, 'y': random.random() * self.height, 'speed': 3 + random.random() * 3})

        def draw_frame():
            self.canvas.delete("all")
            self._draw_cloud(self.center_x - 20, self.center_y - 20, dark=True)
            self._draw_cloud(self.center_x + 20, self.center_y - 10, dark=True)

            for p in self.particles:
                self.canvas.create_line(p['x'], p['y'], p['x'] - 2, p['y'] + 10, fill=Colors.HIGHLIGHT, width=2)
                p['y'] += p['speed']
                p['x'] += math.sin(p['y'] / 10) * 0.5
                if p['y'] > self.height:
                    p['y'] = 0
                    p['x'] = self.center_x + (random.random() - 0.5) * 80
            self.animation_id = self.canvas.after(50, draw_frame)
        draw_frame()

    def _animate_thunder(self):
        import random
        if not self.particles:
            for _ in range(12):
                self.particles.append({'x': self.center_x + (random.random() - 0.5) * 80, 'y': random.random() * self.height, 'speed': 4 + random.random() * 4})
        flash_timer = [0]

        def draw_frame():
            self.canvas.delete("all")
            self._draw_cloud(self.center_x - 20, self.center_y - 20, dark=True)
            self._draw_cloud(self.center_x + 20, self.center_y - 10, dark=True)

            if flash_timer[0] > 0:
                self.canvas.create_rectangle(0, 0, self.width, self.height, fill="#FFFFE0", outline="")
                flash_timer[0] -= 1

            for p in self.particles:
                self.canvas.create_line(p['x'], p['y'], p['x'] - 2, p['y'] + 10, fill=Colors.HIGHLIGHT, width=2)
                p['y'] += p['speed']
                if p['y'] > self.height:
                    p['y'] = 0
                    p['x'] = self.center_x + (random.random() - 0.5) * 80

            if random.random() < 0.02:
                flash_timer[0] = 3
            self.animation_id = self.canvas.after(50, draw_frame)
        draw_frame()

    def _animate_snow(self):
        import random
        if not self.particles:
            for _ in range(12):
                self.particles.append({'x': self.center_x + (random.random() - 0.5) * 80, 'y': random.random() * self.height, 'speed': 1 + random.random() * 2})

        def draw_frame():
            self.canvas.delete("all")
            self._draw_cloud(self.center_x - 20, self.center_y - 20, dark=True)
            self._draw_cloud(self.center_x + 20, self.center_y - 10, dark=True)

            for p in self.particles:
                self.canvas.create_oval(p['x'] - 3, p['y'] - 3, p['x'] + 3, p['y'] + 3, fill="#FFFFFF", outline="")
                p['y'] += p['speed']
                if p['y'] > self.height:
                    p['y'] = 0
                    p['x'] = self.center_x + (random.random() - 0.5) * 80
            self.animation_id = self.canvas.after(50, draw_frame)
        draw_frame()

    def _animate_mist(self):
        def draw_frame():
            self.canvas.delete("all")
            for i in range(5):
                offset = math.sin(datetime.now().timestamp() + i) * 10
                y = self.center_y - 25 + i * 12
                alpha = 0.15 + i * 0.08
                color = f"#{int(150*alpha):02x}{int(160*alpha):02x}{int(170*alpha):02x}"
                self.canvas.create_oval(self.center_x - 45 + offset, y - 15, self.center_x + 45 + offset, y + 15, fill=color, outline="")
            self.animation_id = self.canvas.after(100, draw_frame)
        draw_frame()

    def _draw_cloud(self, x: float, y: float, dark: bool = False):
        color = "#4A4A4A" if dark else "#E0E0E0"
        circles = [(0, 0, 22), (18, -4, 18), (-18, -4, 18), (9, -12, 15), (-9, -12, 15), (32, 0, 12), (-32, 0, 12)]
        for cx, cy, r in circles:
            self.canvas.create_oval(x + cx - r, y + cy - r, x + cx + r, y + cy + r, fill=color, outline="")


class WindCompass:
    def __init__(self, parent: tk.Widget, size: int = 80):
        self.canvas = tk.Canvas(parent, width=size, height=size, bg=Colors.BG_SECONDARY, highlightthickness=0)
        self.size = size
        self.center = size // 2
        self.radius = size // 2 - 10

    def pack(self, **kwargs):
        self.canvas.pack(**kwargs)

    def set_direction(self, degrees: int, wind_speed: float = 0):
        self.canvas.delete("all")

        self.canvas.create_oval(5, 5, self.size - 5, self.size - 5, fill=Colors.BG_PRIMARY, outline=Colors.ACCENT, width=2)

        directions = [("N", 0), ("E", 90), ("S", 180), ("W", 270)]
        for label, deg in directions:
            angle = math.radians(deg - 90)
            x = self.center + (self.radius - 5) * math.cos(angle)
            y = self.center + (self.radius - 5) * math.sin(angle)
            color = Colors.ERROR if label == "N" else Colors.TEXT_SECONDARY
            self.canvas.create_text(x, y, text=label, fill=color, font=("Segoe UI", 7, "bold"))

        for deg in range(0, 360, 45):
            if deg % 90 != 0:
                angle = math.radians(deg - 90)
                x1 = self.center + (self.radius - 12) * math.cos(angle)
                y1 = self.center + (self.radius - 12) * math.sin(angle)
                x2 = self.center + (self.radius - 8) * math.cos(angle)
                y2 = self.center + (self.radius - 8) * math.sin(angle)
                self.canvas.create_line(x1, y1, x2, y2, fill=Colors.TEXT_SECONDARY, width=1)

        # Dynamic arrow length
        min_arrow = 15
        max_arrow = self.radius - 20
        normalized_speed = min(wind_speed / 100, 1)
        arrow_length = min_arrow + (max_arrow - min_arrow) * normalized_speed

        arrow_angle = math.radians(degrees - 90)
        x_end = self.center + arrow_length * math.cos(arrow_angle)
        y_end = self.center + arrow_length * math.sin(arrow_angle)

        self.canvas.create_line(self.center, self.center, x_end, y_end, fill=Colors.HIGHLIGHT, width=3, arrow=tk.LAST)
        self.canvas.create_oval(self.center - 3, self.center - 3, self.center + 3, self.center + 3, fill=Colors.HIGHLIGHT, outline="")
        self.canvas.create_text(self.center, self.center + 22, text=f"{degrees}°", fill=Colors.TEXT_SECONDARY, font=("Segoe UI", 7))


class CountrySelector:
    """Custom combobox with search functionality for countries grouped by region."""
    
    def __init__(self, parent, width=30):
        self.parent = parent
        self.width = width
        self.frame = tk.Frame(parent, bg=Colors.BG_PRIMARY)
        
        # Search entry
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            self.frame, 
            textvariable=self.search_var,
            font=('Segoe UI', 10),
            bg=Colors.BG_SECONDARY, 
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.HIGHLIGHT,
            relief='flat',
            bd=2
        )
        self.search_entry.pack(fill='x', padx=5, pady=3)
        self.search_entry.bind('<KeyRelease>', self._on_search)
        self.search_entry.bind('<FocusIn>', self._on_entry_click)
        self.search_entry.bind('<FocusOut>', self._on_entry_leave)
        
        # Listbox frame
        self.listbox_frame = tk.Frame(self.frame, bg=Colors.BG_SECONDARY, bd=1, relief='solid')
        self.listbox_frame.pack(fill='both', expand=True, padx=5, pady=(0, 5))
        self.listbox_frame.pack_forget()  # Hide initially
        
        # Region listbox
        self.region_var = tk.StringVar()
        self.region_label = tk.Label(
            self.listbox_frame, 
            text=lang_manager.t("regions") + ":",
            font=('Segoe UI', 9, 'bold'),
            bg=Colors.BG_SECONDARY, 
            fg=Colors.TEXT_SECONDARY
        )
        self.region_label.pack(anchor='w', padx=5, pady=(5, 2))
        
        self.region_listbox = tk.Listbox(
            self.listbox_frame,
            font=('Segoe UI', 9),
            bg=Colors.BG_SECONDARY,
            fg=Colors.TEXT_PRIMARY,
            selectbackground=Colors.ACCENT,
            selectforeground=Colors.TEXT_PRIMARY,
            height=3,
            relief='flat',
            bd=0
        )
        self.region_listbox.pack(fill='x', padx=5)
        self.region_listbox.bind('<<ListboxSelect>>', self._on_region_select)
        
        # Countries listbox
        self.country_label = tk.Label(
            self.listbox_frame, 
            text=lang_manager.t("all_countries") + ":",
            font=('Segoe UI', 9, 'bold'),
            bg=Colors.BG_SECONDARY, 
            fg=Colors.TEXT_SECONDARY
        )
        self.country_label.pack(anchor='w', padx=5, pady=(8, 2))
        
        self.country_listbox = tk.Listbox(
            self.listbox_frame,
            font=('Segoe UI', 9),
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_PRIMARY,
            selectbackground=Colors.ACCENT,
            selectforeground=Colors.TEXT_PRIMARY,
            height=8,
            relief='flat',
            bd=0
        )
        self.country_listbox.pack(fill='both', expand=True, padx=5, pady=(0, 5))
        self.country_listbox.bind('<<ListboxSelect>>', self._on_country_select)
        
        # No country button
        self.no_country_btn = tk.Button(
            self.listbox_frame,
            text=lang_manager.t("no_country"),
            font=('Segoe UI', 9),
            bg=Colors.ACCENT,
            fg=Colors.TEXT_PRIMARY,
            relief='flat',
            padx=10,
            pady=3,
            command=self._select_no_country
        )
        self.no_country_btn.pack(pady=(0, 5))
        
        self.is_visible = False
        self.selected_country = ""
        self.current_region = None
        self.all_countries_filtered = []
        
        # Bind click outside to close
        self.parent.bind('<Button-1>', self._check_click_outside, add='+')
        
        self._populate_regions()
    
    def _populate_regions(self):
        self.region_listbox.delete(0, tk.END)
        regions = list(COUNTRIES_BY_REGION.keys())
        for region in regions:
            region_name = REGION_NAMES[lang_manager.current_language].get(region, region)
            self.region_listbox.insert(tk.END, region_name)
        
        # Add "All" option
        self.region_listbox.insert(tk.END, lang_manager.t("all_countries"))
        
        # Select "All" by default
        self.region_listbox.selection_set(tk.END)
        self._populate_countries()
    
    def _populate_countries(self, filter_text=""):
        self.country_listbox.delete(0, tk.END)
        self.all_countries_filtered = []
        
        lang = lang_manager.current_language
        region_key = None
        
        # Get selected region
        selected = self.region_listbox.curselection()
        if selected:
            region_display = self.region_listbox.get(selected[0])
            if region_display == lang_manager.t("all_countries"):
                region_key = None
            else:
                # Find region key from display name
                for rk, rv in REGION_NAMES[lang].items():
                    if rv == region_display:
                        region_key = rk
                        break
        
        # Get countries from selected region or all
        countries = []
        if region_key:
            countries = COUNTRIES_BY_REGION[region_key].get(lang, [])
        else:
            countries = ALL_COUNTRIES.get(lang, [])
        
        # Filter by search text
        filter_text = filter_text.lower()
        for country in countries:
            if not filter_text or country.lower().startswith(filter_text):
                self.country_listbox.insert(tk.END, country)
                self.all_countries_filtered.append(country)
    
    def _on_search(self, event):
        filter_text = self.search_var.get()
        self._populate_countries(filter_text)
    
    def _on_entry_click(self, event):
        placeholder = lang_manager.t("select_country")
        if self.search_var.get() == placeholder:
            self.search_var.set("")
            self.search_entry.config(fg=Colors.TEXT_PRIMARY)
        self.show_list()
    
    def _on_entry_leave(self, event):
        pass  # Don't hide on leave, wait for outside click
    
    def _on_region_select(self, event):
        self._populate_countries(self.search_var.get())
    
    def _on_country_select(self, event):
        selected = self.country_listbox.curselection()
        if selected:
            self.selected_country = self.all_countries_filtered[selected[0]]
            self.search_var.set(self.selected_country)
            self.search_entry.config(fg=Colors.TEXT_PRIMARY)
            self.hide_list()
    
    def _select_no_country(self):
        self.selected_country = ""
        self.search_var.set("")
        self.hide_list()
    
    def show_list(self):
        if not self.is_visible:
            self.listbox_frame.pack(fill='both', expand=True, padx=5, pady=(0, 5))
            self.is_visible = True
            self._populate_regions()
    
    def hide_list(self):
        if self.is_visible:
            self.listbox_frame.pack_forget()
            self.is_visible = False
    
    def _check_click_outside(self, event):
        # Check if click is outside the selector
        try:
            if not self.frame.winfo_containing(event.x_root, event.y_root) in [self.frame, self.search_entry, self.listbox_frame, self.region_listbox, self.country_listbox]:
                self.hide_list()
        except:
            pass
    
    def get(self):
        return self.selected_country
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)


class WeatherWidget:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("WeatherCheck")
        self.root.geometry("450x720")
        self.root.resizable(False, False)
        self.root.configure(bg=Colors.BG_PRIMARY)
        self.root.overrideredirect(True)

        self.api = WeatherAPI()
        self.recent_cities = RecentCitiesManager(str(Config.RECENT_CITIES_FILE))

        self.current_city: str = Config.DEFAULT_CITY
        self.weather_data: Optional[WeatherData] = None
        self.refresh_job: Optional[str] = None
        self.is_loading: bool = False
        self.drag_data = {'x': 0, 'y': 0}

        self.create_widgets()
        self.fetch_weather(Config.DEFAULT_CITY)
        self.start_auto_refresh()

    def create_widgets(self):
        # Title Bar
        self.title_bar = tk.Frame(self.root, bg=Colors.BG_SECONDARY, height=35)
        self.title_bar.pack(fill='x', side='top')
        self.title_bar.bind('<Button-1>', self.on_drag_start)
        self.title_bar.bind('<B1-Motion>', self.on_drag_motion)

        title_label = tk.Label(self.title_bar, text="WeatherCheck", font=('Segoe UI', 12, 'bold'), bg=Colors.BG_SECONDARY, fg=Colors.HIGHLIGHT, padx=10)
        title_label.pack(side='left', pady=5)
        title_label.bind('<Button-1>', self.on_drag_start)
        title_label.bind('<B1-Motion>', self.on_drag_motion)

        self.lang_btn = tk.Button(self.title_bar, text="EN", font=('Segoe UI', 9, 'bold'), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY, borderwidth=0, padx=8, cursor='hand2', command=self.toggle_language)
        self.lang_btn.pack(side='left', padx=5)
        self.lang_btn.bind('<Enter>', lambda e: e.widget.config(fg=Colors.HIGHLIGHT))
        self.lang_btn.bind('<Leave>', lambda e: e.widget.config(fg=Colors.TEXT_SECONDARY))

        self.status_indicator = tk.Label(self.title_bar, text="●", font=('Segoe UI', 10), bg=Colors.BG_SECONDARY, fg=Colors.SUCCESS, padx=5)
        self.status_indicator.pack(side='right', pady=5)

        self.ontop_btn = tk.Button(self.title_bar, text="📌", font=('Segoe UI', 10), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY, borderwidth=0, padx=8, cursor='hand2', command=self.toggle_always_on_top)
        self.ontop_btn.pack(side='right', padx=2)
        self.ontop_btn.bind('<Enter>', lambda e: e.widget.config(fg=Colors.HIGHLIGHT))
        self.ontop_btn.bind('<Leave>', lambda e: e.widget.config(fg=Colors.TEXT_SECONDARY))

        min_btn = tk.Button(self.title_bar, text="─", font=('Segoe UI', 12), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY, borderwidth=0, padx=10, cursor='hand2', command=self.minimize_window)
        min_btn.pack(side='right', padx=2)
        min_btn.bind('<Enter>', lambda e: e.widget.config(fg=Colors.HIGHLIGHT))
        min_btn.bind('<Leave>', lambda e: e.widget.config(fg=Colors.TEXT_SECONDARY))

        close_btn = tk.Button(self.title_bar, text="×", font=('Segoe UI', 14), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY, borderwidth=0, padx=8, cursor='hand2', command=self.on_closing)
        close_btn.pack(side='right', padx=2)
        close_btn.bind('<Enter>', lambda e: e.widget.config(fg=Colors.ERROR))
        close_btn.bind('<Leave>', lambda e: e.widget.config(fg=Colors.TEXT_SECONDARY))

        # Search Section
        search_frame = tk.Frame(self.root, bg=Colors.BG_PRIMARY)
        search_frame.pack(fill='x', padx=20, pady=10)

        self.city_entry = tk.Entry(search_frame, font=('Segoe UI', 13), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY, insertbackground=Colors.HIGHLIGHT, relief='flat', bd=2)
        self.city_entry.pack(side='left', fill='x', expand=True, padx=(0, 8))
        self.city_entry.insert(0, lang_manager.t("search_placeholder"))
        self.city_entry.bind('<FocusIn>', self._on_entry_click)
        self.city_entry.bind('<FocusOut>', self._on_entry_leave)
        self.city_entry.bind('<Return>', lambda _: self.search_city())
        self.city_entry.config(highlightbackground=Colors.ACCENT, highlightthickness=1)

        search_btn = tk.Button(search_frame, text="🔍", font=('Segoe UI', 14), bg=Colors.HIGHLIGHT, fg=Colors.BG_PRIMARY, borderwidth=0, padx=12, pady=4, cursor='hand2', command=self.search_city)
        search_btn.pack(side='right')
        search_btn.bind('<Enter>', lambda e: e.widget.config(bg=Colors.ACCENT))
        search_btn.bind('<Leave>', lambda e: e.widget.config(bg=Colors.HIGHLIGHT))

        refresh_btn = tk.Button(search_frame, text="↻", font=('Segoe UI', 14), bg=Colors.ACCENT, fg=Colors.TEXT_PRIMARY, borderwidth=0, padx=12, pady=4, cursor='hand2', command=self.manual_refresh)
        refresh_btn.pack(side='right', padx=(5, 0))
        refresh_btn.bind('<Enter>', lambda e: e.widget.config(bg=Colors.HIGHLIGHT, fg=Colors.BG_PRIMARY))
        refresh_btn.bind('<Leave>', lambda e: e.widget.config(bg=Colors.ACCENT, fg=Colors.TEXT_PRIMARY))

        # Country Selector
        country_frame = tk.Frame(self.root, bg=Colors.BG_PRIMARY)
        country_frame.pack(fill='x', padx=20, pady=(0, 10))
        self.country_selector = CountrySelector(country_frame)

        # Recent Cities
        self.recent_frame = tk.Frame(self.root, bg=Colors.BG_PRIMARY)
        self.recent_frame.pack(fill='x', padx=20, pady=(0, 10))

        recent_label = tk.Label(self.recent_frame, text=f"{lang_manager.t('recent')}:", font=('Segoe UI', 10), bg=Colors.BG_PRIMARY, fg=Colors.TEXT_SECONDARY)
        recent_label.pack(side='left')

        self.recent_buttons_frame = tk.Frame(self.recent_frame, bg=Colors.BG_PRIMARY)
        self.recent_buttons_frame.pack(side='left', fill='x', expand=True, padx=10)
        self.update_recent_cities_buttons()

        # Main Weather Card
        main_card = tk.Frame(self.root, bg=Colors.BG_SECONDARY, relief='flat')
        main_card.pack(fill='x', padx=20, pady=5)
        main_card.config(highlightbackground=Colors.ACCENT, highlightthickness=1)

        self.weather_canvas = AnimatedCanvas(main_card, width=110, height=90)
        self.weather_canvas.pack(pady=(10, 5))

        self.city_label = tk.Label(main_card, text="--", font=('Segoe UI', 18, 'bold'), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.city_label.pack()

        self.temp_label = tk.Label(main_card, text="--°", font=('Segoe UI', 56, 'bold'), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.temp_label.pack()

        self.feels_like_label = tk.Label(main_card, text=f"{lang_manager.t('feels_like')} --°", font=('Segoe UI', 13), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY)
        self.feels_like_label.pack()

        self.desc_label = tk.Label(main_card, text="--", font=('Segoe UI', 15), bg=Colors.BG_SECONDARY, fg=Colors.HIGHLIGHT)
        self.desc_label.pack(pady=(5, 15))

        # Wind Card
        wind_card = tk.Frame(self.root, bg=Colors.BG_SECONDARY, relief='flat')
        wind_card.pack(fill='x', padx=20, pady=5)
        wind_card.config(highlightbackground=Colors.ACCENT, highlightthickness=1)

        wind_title = tk.Label(wind_card, text=lang_manager.t("wind"), font=('Segoe UI', 11, 'bold'), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY)
        wind_title.pack(pady=(10, 5))

        wind_info = tk.Frame(wind_card, bg=Colors.BG_SECONDARY)
        wind_info.pack(pady=5)

        wind_data_frame = tk.Frame(wind_info, bg=Colors.BG_SECONDARY)
        wind_data_frame.pack(side='left', padx=15)

        self.wind_speed_label = tk.Label(wind_data_frame, text=f"{lang_manager.t('speed')}: -- km/h", font=('Segoe UI', 13), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.wind_speed_label.pack(anchor='w')

        self.wind_dir_label = tk.Label(wind_data_frame, text=f"{lang_manager.t('direction')}: --", font=('Segoe UI', 13), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.wind_dir_label.pack(anchor='w')

        self.compass = WindCompass(wind_info, size=70)
        self.compass.pack(side='right', padx=10)

        # Details Card
        details_card = tk.Frame(self.root, bg=Colors.BG_SECONDARY, relief='flat')
        details_card.pack(fill='x', padx=20, pady=5)
        details_card.config(highlightbackground=Colors.ACCENT, highlightthickness=1)

        details_title = tk.Label(details_card, text=lang_manager.t("details"), font=('Segoe UI', 11, 'bold'), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY)
        details_title.pack(pady=(10, 10))

        details_grid = tk.Frame(details_card, bg=Colors.BG_SECONDARY)
        details_grid.pack(pady=(0, 15))

        self.humidity_label = tk.Label(details_grid, text=f"💧 {lang_manager.t('humidity')}: --%", font=('Segoe UI', 12), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.humidity_label.grid(row=0, column=0, padx=20, pady=5)

        self.pressure_label = tk.Label(details_grid, text=f"🌡️ {lang_manager.t('pressure')}: -- hPa", font=('Segoe UI', 12), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.pressure_label.grid(row=0, column=1, padx=20, pady=5)

        self.visibility_label = tk.Label(details_grid, text=f"👁️ {lang_manager.t('visibility')}: -- km", font=('Segoe UI', 12), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.visibility_label.grid(row=1, column=0, padx=20, pady=5)

        self.cloudiness_label = tk.Label(details_grid, text=f"☁️ {lang_manager.t('clouds')}: --%", font=('Segoe UI', 12), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.cloudiness_label.grid(row=1, column=1, padx=20, pady=5)

        self.aqi_label = tk.Label(details_grid, text=f"🌬️ {lang_manager.t('aqi')}: N/A", font=('Segoe UI', 12), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.aqi_label.grid(row=2, column=0, padx=20, pady=5)

        self.precip_label = tk.Label(details_grid, text=f"🌧️ {lang_manager.t('precipitation')}: --%", font=('Segoe UI', 12), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)
        self.precip_label.grid(row=2, column=1, padx=20, pady=5)

        self.updated_label = tk.Label(details_card, text=f"🕐 {lang_manager.t('updated')}: --", font=('Segoe UI', 10), bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY)
        self.updated_label.pack(pady=(5, 10))

        self.loading_label = tk.Label(self.root, text="", font=('Segoe UI', 12), bg=Colors.BG_PRIMARY, fg=Colors.HIGHLIGHT)
        self.loading_label.pack(pady=5)

        border_frame = tk.Frame(self.root, bg=Colors.ACCENT, height=2)
        border_frame.pack(fill='x', side='bottom')

    def toggle_language(self):
        if lang_manager.current_language == "en":
            lang_manager.set_language("ru")
            self.lang_btn.config(text="RU")
        else:
            lang_manager.set_language("en")
            self.lang_btn.config(text="EN")
        self.update_ui_texts()
        # Update country selector
        self.country_selector._populate_regions()

    def update_ui_texts(self):
        t = lang_manager.t

        if self.city_entry.get() in ["Enter city name...", "Введите город..."]:
            self.city_entry.delete(0, tk.END)
            self.city_entry.insert(0, t("search_placeholder"))
            self.city_entry.config(fg=Colors.TEXT_SECONDARY)

        self.feels_like_label.config(text=f"{t('feels_like')} --°")
        self.wind_speed_label.config(text=f"{t('speed')}: -- km/h")
        self.wind_dir_label.config(text=f"{t('direction')}: --")
        self.humidity_label.config(text=f"💧 {t('humidity')}: --%")
        self.pressure_label.config(text=f"🌡️ {t('pressure')}: -- hPa")
        self.visibility_label.config(text=f"👁️ {t('visibility')}: -- km")
        self.cloudiness_label.config(text=f"☁️ {t('clouds')}: --%")
        self.aqi_label.config(text=f"🌬️ {t('aqi')}: N/A")
        self.precip_label.config(text=f"🌧️ {t('precipitation')}: --%")
        self.updated_label.config(text=f"🕐 {t('updated')}: --")

    def update_recent_cities_buttons(self):
        for widget in self.recent_buttons_frame.winfo_children():
            widget.destroy()

        recent_cities = self.recent_cities.get_all()
        if recent_cities:
            for city in recent_cities:
                btn = tk.Button(self.recent_buttons_frame, text=city, font=('Segoe UI', 9), bg=Colors.ACCENT, fg=Colors.TEXT_PRIMARY, borderwidth=0, padx=8, pady=2, cursor='hand2', command=lambda c=city: self.search_specific_city(c))
                btn.pack(side='left', padx=2)
                btn.bind('<Enter>', lambda e: e.widget.config(bg=Colors.HIGHLIGHT, fg=Colors.BG_PRIMARY))
                btn.bind('<Leave>', lambda e: e.widget.config(bg=Colors.ACCENT, fg=Colors.TEXT_PRIMARY))
        else:
            no_recent = tk.Label(self.recent_buttons_frame, text=lang_manager.t("no_recent"), font=('Segoe UI', 10), bg=Colors.BG_PRIMARY, fg=Colors.TEXT_SECONDARY)
            no_recent.pack(side='left')

    def _on_entry_click(self, event):
        placeholder = lang_manager.t("search_placeholder")
        if self.city_entry.get() == placeholder:
            self.city_entry.delete(0, tk.END)
            self.city_entry.config(fg=Colors.TEXT_PRIMARY)

    def _on_entry_leave(self, event):
        placeholder = lang_manager.t("search_placeholder")
        if self.city_entry.get() == "":
            self.city_entry.insert(0, placeholder)
            self.city_entry.config(fg=Colors.TEXT_SECONDARY)

    def on_drag_start(self, event):
        self.drag_data['x'] = event.x
        self.drag_data['y'] = event.y

    def on_drag_motion(self, event):
        delta_x = event.x - self.drag_data['x']
        delta_y = event.y - self.drag_data['y']
        x = self.root.winfo_x() + delta_x
        y = self.root.winfo_y() + delta_y
        self.root.geometry(f'+{x}+{y}')

    def toggle_always_on_top(self):
        is_on_top = self.root.attributes('-topmost')
        self.root.attributes('-topmost', not is_on_top)
        self.ontop_btn.config(fg=Colors.HIGHLIGHT if not is_on_top else Colors.TEXT_SECONDARY)

    def minimize_window(self):
        self.root.withdraw()
        self.root.update()
        try:
            self.root.iconify()
        except tk.TclError:
            pass
        self.root.after(100, self._check_minimized)

    def _check_minimized(self):
        pass

    def search_specific_city(self, city: str):
        self.fetch_weather(city)

    def search_city(self):
        city = self.city_entry.get().strip()
        placeholder = lang_manager.t("search_placeholder")
        if not city or city == placeholder:
            messagebox.showwarning(lang_manager.t("input_required"), lang_manager.t("enter_city"))
            return
        
        # Get selected country
        country = self.country_selector.get()
        
        # Build search query
        if country:
            search_query = f"{city}, {country}"
        else:
            search_query = city
            
        self.fetch_weather(search_query)

    def fetch_weather(self, city: str):
        if self.is_loading:
            return
        self.show_loading(lang_manager.t("fetching"))
        self.set_status(Colors.WARNING)
        thread = Thread(target=self._fetch_weather_thread, args=(city,), daemon=True)
        thread.start()

    def _fetch_weather_thread(self, city: str):
        try:
            data = self.api.get_weather(city)
            
            # Try to get AQI data
            aqi_data = None
            lat = data.get('coord', {}).get('lat')
            lon = data.get('coord', {}).get('lon')
            if lat and lon:
                aqi_data = self.api.get_aqi(lat, lon)
            
            weather = WeatherData(data, city, aqi_data)
            self.root.after(0, lambda: self.update_weather_display(weather))

        except ValueError as e:
            self.root.after(0, lambda: self.show_error(str(e)))
        except ConnectionError:
            self.root.after(0, lambda: self.show_error(lang_manager.t("city_not_found")))
        except requests.exceptions.Timeout:
            self.root.after(0, lambda: self.show_error("Timeout"))
        except Exception as e:
            self.root.after(0, lambda: self.show_error(f"Error: {str(e)}"))

    def update_weather_display(self, weather: WeatherData):
        try:
            self.weather_data = weather
            self.current_city = weather.city_name
            self.recent_cities.add(weather.full_city_name)
            self.update_recent_cities_buttons()

            t = lang_manager.t
            directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']

            self.city_label.config(text=weather.full_city_name)
            self.temp_label.config(text=f"{weather.temperature}°")
            self.feels_like_label.config(text=f"{t('feels_like')} {weather.feels_like}°")
            self.desc_label.config(text=weather.description)

            self.weather_canvas.start_animation(weather.icon_code)

            self.wind_speed_label.config(text=f"{t('speed')}: {weather.wind_speed} km/h")
            compass_dir = directions[round(weather.wind_deg / 22.5) % 16]
            self.wind_dir_label.config(text=f"{t('direction')}: {compass_dir} ({weather.wind_deg}°)")

            self.compass.set_direction(weather.wind_deg, weather.wind_speed)

            self.humidity_label.config(text=f"💧 {t('humidity')}: {weather.humidity}%")
            self.pressure_label.config(text=f"🌡️ {t('pressure')}: {weather.pressure} hPa")
            self.visibility_label.config(text=f"👁️ {t('visibility')}: {weather.visibility} km")
            self.cloudiness_label.config(text=f"☁️ {t('clouds')}: {weather.cloudiness}%")
            
            # AQI display
            aqi_text = f"🌬️ {t('aqi')}: {weather.aqi_label}"
            if weather.aqi:
                aqi_text = f"🌬️ {t('aqi')}: {weather.aqi} ({weather.aqi_label})"
            self.aqi_label.config(text=aqi_text)
            
            # Precipitation with type (rain/snow)
            precip_type = weather.precipitation_type
            if precip_type:
                precip_icon = "🌧️" if precip_type == t("rain") else "❄️"
                self.precip_label.config(text=f"{precip_icon} {t('precipitation')}: {weather.precipitation_prob}% ({precip_type})")
            else:
                self.precip_label.config(text=f"🌧️ {t('precipitation')}: {weather.precipitation_prob}%")

            now = datetime.now().strftime("%H:%M")
            self.updated_label.config(text=f"🕐 {t('updated')}: {now}")

            self.set_status(Colors.SUCCESS)
            self.hide_loading()

        except Exception as e:
            self.show_error(f"Error: {str(e)}")

    def show_loading(self, message: str):
        self.is_loading = True
        self.loading_label.config(text=f"⏳ {message}")

    def hide_loading(self):
        self.is_loading = False
        self.loading_label.config(text="")

    def set_status(self, color: str):
        self.status_indicator.config(fg=color)

    def show_error(self, message: str):
        self.hide_loading()
        self.set_status(Colors.ERROR)
        messagebox.showerror(lang_manager.t("error"), message)

    def manual_refresh(self):
        if self.current_city:
            self.fetch_weather(self.current_city)

    def start_auto_refresh(self):
        self.refresh_job = self.root.after(Config.REFRESH_INTERVAL, self.auto_refresh)

    def auto_refresh(self):
        if self.current_city:
            self.fetch_weather(self.current_city)
        self.refresh_job = self.root.after(Config.REFRESH_INTERVAL, self.auto_refresh)

    def on_closing(self):
        if self.refresh_job:
            self.root.after_cancel(self.refresh_job)
        self.weather_canvas.clear()
        self.root.destroy()


def main():
    root = tk.Tk()
    root.update_idletasks()
    width = 450
    height = 720
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    app = WeatherWidget(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == '__main__':
    main()
