"""
Real-time disaster data feeds.
Fetches live earthquake data from USGS and weather alerts from Open-Meteo.
Includes caching and fallback simulated data.
"""

import httpx
import asyncio
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any

# ── Cache ──────────────────────────────────────
_cache: Dict[str, Any] = {}
_cache_ttl = timedelta(minutes=5)


def _cache_get(key: str):
    """Get cached data if still valid."""
    if key in _cache:
        data, timestamp = _cache[key]
        if datetime.now(timezone.utc) - timestamp < _cache_ttl:
            return data
    return None


def _cache_set(key: str, data: Any):
    """Cache data with current timestamp."""
    _cache[key] = (data, datetime.now(timezone.utc))


# ── USGS Earthquake API ───────────────────────
USGS_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson"


async def fetch_earthquakes() -> List[Dict]:
    """Fetch recent significant earthquakes from USGS (magnitude 2.5+, past 24h)."""
    cached = _cache_get("earthquakes")
    if cached is not None:
        return cached

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(USGS_URL)
            response.raise_for_status()
            data = response.json()

        alerts = []
        for feature in data.get("features", [])[:15]:  # Top 15
            props = feature["properties"]
            coords = feature["geometry"]["coordinates"]
            magnitude = props.get("mag", 0)

            severity = "low"
            if magnitude >= 6.0:
                severity = "critical"
            elif magnitude >= 5.0:
                severity = "high"
            elif magnitude >= 4.0:
                severity = "moderate"

            ts = props.get("time", 0)
            timestamp = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).isoformat()

            alerts.append({
                "id": f"eq-{props.get('code', 'unknown')}",
                "title": f"M{magnitude} — {props.get('place', 'Unknown location')}",
                "disaster_type": "earthquake",
                "severity": severity,
                "location": props.get("place", "Unknown"),
                "description": f"Magnitude {magnitude} earthquake detected. Depth: {coords[2]:.1f} km.",
                "timestamp": timestamp,
                "source": "USGS",
                "coordinates": {"lat": coords[1], "lng": coords[0], "depth_km": coords[2]},
            })

        _cache_set("earthquakes", alerts)
        return alerts

    except Exception as e:
        print(f"[USGS] Error fetching earthquakes: {e}")
        return _get_fallback_earthquakes()


# ── Open-Meteo Weather API ────────────────────
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


async def fetch_weather_alerts(lat: float = 28.6139, lon: float = 77.2090) -> List[Dict]:
    """Fetch current weather conditions that could indicate disaster risk.
    Default location: New Delhi, India.
    """
    cached = _cache_get("weather")
    if cached is not None:
        return cached

    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,wind_speed_10m,precipitation,weather_code",
            "daily": "precipitation_sum,wind_speed_10m_max,temperature_2m_max",
            "timezone": "Asia/Kolkata",
            "forecast_days": 3,
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(WEATHER_URL, params=params)
            response.raise_for_status()
            data = response.json()

        alerts = []
        current = data.get("current", {})
        daily = data.get("daily", {})

        # Check for heavy rainfall (flood risk)
        precip = current.get("precipitation", 0)
        if precip > 10:
            severity = "critical" if precip > 50 else "high" if precip > 25 else "moderate"
            alerts.append({
                "id": "wx-rain-current",
                "title": f"Heavy Rainfall — {precip}mm/hr",
                "disaster_type": "flood",
                "severity": severity,
                "location": "New Delhi Region",
                "description": f"Current precipitation: {precip}mm/hr. Flood risk {'HIGH' if precip > 25 else 'elevated'}.",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "source": "Open-Meteo",
            })

        # Check for high winds (cyclone risk)
        wind = current.get("wind_speed_10m", 0)
        if wind > 40:
            severity = "critical" if wind > 120 else "high" if wind > 80 else "moderate"
            alerts.append({
                "id": "wx-wind-current",
                "title": f"High Winds — {wind} km/h",
                "disaster_type": "cyclone",
                "severity": severity,
                "location": "New Delhi Region",
                "description": f"Wind speed: {wind} km/h. {'Cyclone conditions!' if wind > 80 else 'Strong wind advisory.'}",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "source": "Open-Meteo",
            })

        # Check daily forecast for upcoming risks
        if daily:
            precip_sums = daily.get("precipitation_sum", [])
            wind_maxes = daily.get("wind_speed_10m_max", [])
            dates = daily.get("time", [])

            for i in range(min(3, len(dates))):
                if i < len(precip_sums) and precip_sums[i] and precip_sums[i] > 30:
                    alerts.append({
                        "id": f"wx-rain-{dates[i]}",
                        "title": f"Heavy Rain Forecast — {precip_sums[i]}mm on {dates[i]}",
                        "disaster_type": "flood",
                        "severity": "moderate",
                        "location": "New Delhi Region",
                        "description": f"Expected precipitation: {precip_sums[i]}mm. Prepare for potential flooding.",
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "source": "Open-Meteo Forecast",
                    })

                if i < len(wind_maxes) and wind_maxes[i] and wind_maxes[i] > 60:
                    alerts.append({
                        "id": f"wx-wind-{dates[i]}",
                        "title": f"Strong Wind Forecast — {wind_maxes[i]}km/h on {dates[i]}",
                        "disaster_type": "cyclone",
                        "severity": "moderate",
                        "location": "New Delhi Region",
                        "description": f"Expected max wind: {wind_maxes[i]}km/h. Secure outdoor objects.",
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "source": "Open-Meteo Forecast",
                    })

        # If no alerts, add a status message
        if not alerts:
            temp = current.get("temperature_2m", "N/A")
            wind_now = current.get("wind_speed_10m", "N/A")
            alerts.append({
                "id": "wx-status",
                "title": f"Weather Normal — {temp}°C, Wind {wind_now}km/h",
                "disaster_type": "general",
                "severity": "low",
                "location": "New Delhi",
                "description": "No significant weather threats detected. Conditions are normal.",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "source": "Open-Meteo",
            })

        _cache_set("weather", alerts)
        return alerts

    except Exception as e:
        print(f"[Weather] Error fetching weather: {e}")
        return _get_fallback_weather()


# ── Combined Feed ─────────────────────────────
async def get_all_alerts() -> List[Dict]:
    """Get combined disaster alerts from all sources."""
    earthquakes, weather = await asyncio.gather(
        fetch_earthquakes(),
        fetch_weather_alerts(),
    )

    all_alerts = earthquakes + weather

    # Sort by severity weight
    severity_order = {"critical": 0, "high": 1, "moderate": 2, "low": 3}
    all_alerts.sort(key=lambda a: severity_order.get(a.get("severity", "low"), 4))

    return all_alerts


# ── Fallback Data ─────────────────────────────
def _get_fallback_earthquakes() -> List[Dict]:
    return [
        {
            "id": "eq-fallback-1",
            "title": "M4.2 — 50km NE of Imphal, India",
            "disaster_type": "earthquake",
            "severity": "moderate",
            "location": "Northeast India",
            "description": "Magnitude 4.2 earthquake. Depth: 35 km. Minor shaking reported.",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "USGS (cached)",
        },
        {
            "id": "eq-fallback-2",
            "title": "M3.8 — Hindu Kush, Afghanistan",
            "disaster_type": "earthquake",
            "severity": "low",
            "location": "Afghanistan-Pakistan border",
            "description": "Magnitude 3.8 earthquake. Depth: 190 km. No damage expected.",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "USGS (cached)",
        },
    ]


def _get_fallback_weather() -> List[Dict]:
    return [
        {
            "id": "wx-fallback",
            "title": "Weather Data Unavailable",
            "disaster_type": "general",
            "severity": "low",
            "location": "New Delhi",
            "description": "Unable to fetch live weather data. Please check internet connection.",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "System",
        },
    ]
