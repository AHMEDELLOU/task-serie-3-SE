from __future__ import annotations

import requests
from typing import Dict, Any
from datetime import datetime


# =========================
# HTTP helper
# =========================
def _get_json(url: str, params: Dict[str, Any], timeout: int = 20) -> Dict[str, Any]:
    r = requests.get(url, params=params, timeout=timeout)
    r.raise_for_status()
    return r.json()


# =========================
# Tool 1: Get Coordinates (Open-Meteo Geocoding)
# =========================
def get_coordinates(city: str) -> Dict[str, Any]:
    """
    Returns:
    {
      "name": str,
      "country": str,
      "lat": float,
      "lon": float,
      "timezone": str
    }
    """
    data = _get_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": city, "count": 1, "language": "en", "format": "json"},
    )

    results = data.get("results") or []
    if not results:
        raise ValueError(f"City not found: {city}")

    r0 = results[0]
    return {
        "name": r0.get("name", city),
        "country": r0.get("country", "Unknown"),
        "lat": float(r0["latitude"]),
        "lon": float(r0["longitude"]),
        "timezone": r0.get("timezone", "UTC"),
    }


# =========================
# Tool 2: Get Current Weather (Open-Meteo Forecast API)
# =========================
def get_current_weather(lat: float, lon: float) -> Dict[str, Any]:
    """
    Returns:
    {
      "temperature_c": float,
      "wind_kmh": float,
      "weather_code": int,
      "observed_at": "YYYY-MM-DD HH:MM:SS",  # local time from Open-Meteo
      "timezone": str
    }
    """
    data = _get_json(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": lat,
            "longitude": lon,
            "current_weather": "true",
            "windspeed_unit": "kmh",
            "timezone": "auto",
        },
    )

    cw = data.get("current_weather")
    if not cw:
        raise ValueError("Weather data not available")

    # Open-Meteo gives local datetime in 'time' like: "2025-12-18T02:30"
    raw_time = str(cw.get("time", "")).strip()
    cleaned = raw_time.replace("T", " ").strip()

    # normalize to include seconds
    observed_at = cleaned
    try:
        dt = datetime.fromisoformat(cleaned)
        observed_at = dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        # keep best-effort string
        if len(observed_at) == 16:  # "YYYY-MM-DD HH:MM"
            observed_at = observed_at + ":00"

    return {
        "temperature_c": float(cw.get("temperature")),
        "wind_kmh": float(cw.get("windspeed")),
        "weather_code": int(cw.get("weathercode")),
        "observed_at": observed_at,
        "timezone": str(data.get("timezone", "Unknown")),
    }


# =========================
# Tool 3: Get Local Time (Reliable: derived from Open-Meteo local observed time)
# =========================
def get_time(lat: float, lon: float) -> Dict[str, str]:
    """
    Returns:
    {
      "local_date": "YYYY-MM-DD",
      "local_time": "HH:MM:SS"
    }
    """
    w = get_current_weather(lat, lon)
    observed_at = w.get("observed_at", "Unknown")

    if observed_at == "Unknown":
        return {"local_date": "Unknown", "local_time": "Unknown"}

    # observed_at expected: "YYYY-MM-DD HH:MM:SS"
    parts = observed_at.split(" ")
    if len(parts) != 2:
        return {"local_date": "Unknown", "local_time": "Unknown"}

    return {"local_date": parts[0], "local_time": parts[1]}
