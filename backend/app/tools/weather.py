from __future__ import annotations

import requests

# Minimal WMO weather interpretation codes (common ones)
# Open-Meteo follows WMO interpretation codes.
WMO_CODE_TO_TEXT = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def _get_json(url: str, params: dict) -> dict:
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    return r.json()


def fetch_weather(city: str) -> str:
    """Fetch current weather for a city. Input: a city name like 'Pune' or 'Paris'."""
    city = (city or "").strip()
    if not city:
        return "Please provide a city name."

    geo = _get_json(GEO_URL, {"name": city, "count": 1, "language": "en", "format": "json"})
    results = geo.get("results") or []
    if not results:
        return f"I couldn't find a location for '{city}'. Try a more specific city name."

    loc = results[0]
    name = loc.get("name")
    country = loc.get("country")
    admin1 = loc.get("admin1")
    latitude = loc.get("latitude")
    longitude = loc.get("longitude")

    forecast = _get_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "timezone": "auto",
        },
    )

    current = forecast.get("current") or {}
    temp = current.get("temperature_2m")
    hum = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")
    code = current.get("weather_code")

    condition = WMO_CODE_TO_TEXT.get(int(code)) if code is not None else None

    place_bits = [x for x in [name, admin1, country] if x]
    place = ", ".join(place_bits) if place_bits else city

    parts = [f"Current weather in {place}:"]
    if temp is not None:
        parts.append(f"{temp}°C")
    if condition:
        parts.append(condition)
    if hum is not None:
        parts.append(f"Humidity {hum}%")
    if wind is not None:
        parts.append(f"Wind {wind} km/h")

    return " | ".join(parts)
