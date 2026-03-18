"""
Weather Fetcher using Open-Meteo (NO API KEY NEEDED)
Runs in background thread & updates backend/weather.json every 10 minutes.
"""

import requests
import json
import time
import logging
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent
WEATHER_JSON_PATH = BASE_DIR / "weather.json"
CONFIG_JSON_PATH = BASE_DIR / "config.json"

logging.basicConfig(
    filename=str(BASE_DIR / "weather.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ===========================================================
# Load ZONES + CONFIG from config.json (CORRECT FILE)
# ===========================================================
def load_zone_config():
    try:
        with open(CONFIG_JSON_PATH, "r") as f:
            j = json.load(f)

        zones = j.get("zones", {})
        lookahead_hours = j.get("lookahead_hours", 6)

        return zones, lookahead_hours

    except Exception as e:
        logging.error(f"Failed reading config.json: {e}")
        return {}, 6


# ===========================================================
# Fetch weather from Open-Meteo with correct timezone
# ===========================================================
def fetch_open_meteo(lat, lon, lookahead=6):
    """
    Fetch hourly forecast using IST timezone.
    Extract:
      - next <lookahead> hours rain sum
      - precipitation probability (Open-Meteo has real POP now)
      - temperature (current)
      - humidity (current)
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "precipitation,precipitation_probability,temperature_2m,relative_humidity_2m",
        "forecast_days": 1,
        "timezone": "Asia/Kolkata"    # FIXED: correct local time
    }

    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()

        hourly = data.get("hourly", {})
        precip = hourly.get("precipitation", [])
        pop = hourly.get("precipitation_probability", [])
        temps = hourly.get("temperature_2m", [])
        hums = hourly.get("relative_humidity_2m", [])

        # Rain mm next <lookahead> hours
        rain_6h = sum(precip[:lookahead]) if len(precip) >= lookahead else sum(precip)

        # POP: highest probability in next <lookahead> hours
        rain_prob = max(pop[:lookahead]) if pop else 0

        # Current temperature and humidity (index 0 = current IST hour)
        temp_now = temps[0] if temps else None
        hum_now = hums[0] if hums else None

        return {
            "rain_mm": round(rain_6h, 2),
            "rain_probability": rain_prob,
            "temp": temp_now,
            "humidity": hum_now,
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    except Exception as e:
        logging.error(f"Error fetching weather for {lat},{lon}: {e}")
        return None


# ===========================================================
# Update weather.json with latest results
# ===========================================================
def update_weather_file(results):
    base = {}

    try:
        if WEATHER_JSON_PATH.exists():
            with open(WEATHER_JSON_PATH, "r") as f:
                base = json.load(f)
    except:
        base = {}

    base["zones"] = base.get("zones", {})
    for z, data in results.items():
        base["zones"][z] = data

    with open(WEATHER_JSON_PATH, "w") as f:
        json.dump(base, f, indent=2)

    logging.info("weather.json updated")


# ===========================================================
# Background Loop
# ===========================================================
def run_loop():
    logging.info("Weather fetcher started (IST timezone enabled).")

    while True:
        zones, lookahead = load_zone_config()
        results = {}

        for zone_id, coords in zones.items():
            if not isinstance(coords, list) or len(coords) != 2:
                logging.error(f"Invalid coords for zone {zone_id}: {coords}")
                continue

            lat, lon = coords
            weather_data = fetch_open_meteo(lat, lon, lookahead)

            if weather_data:
                results[zone_id] = weather_data
            else:
                logging.error(f"Failed to get weather for {zone_id}")

        if results:
            update_weather_file(results)

        time.sleep(600)  # run every 10 min
