"""Cached, user-triggered lookup with independent provider and manual fallbacks."""
import json
import sqlite3
import threading
import time
from pathlib import Path

import requests

from config.config import get_config_value

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_PATH = BASE_DIR / "database" / "geocoding_cache.db"
NOMINATIM_URL = get_config_value(
    "GEOCODING_URL", "https://nominatim.openstreetmap.org/search"
)
OPEN_METEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
HEADERS = {"User-Agent": "AtlasMind-StudentTravelPlanner/2.0 (https://github.com/introducingrit/AtlasMind)"}
REQUEST_LOCK = threading.Lock()
LAST_REQUEST = 0.0
NOMINATIM_RETRY_AFTER = 0.0

# Representative country center (CIA World Factbook, geographic coordinates).
# Explicit fallback for the reported India lookup failure, not a precise attraction.
COUNTRY_CENTERS = {"india": (20.0, 77.0, "India")}


def initialize_cache():
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(CACHE_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS geocode_results_v2 (
                query TEXT PRIMARY KEY,
                result TEXT NOT NULL,
                cached_at REAL NOT NULL
            )
        """)


def coordinate_result(latitude, longitude, label, source, precision="place"):
    latitude, longitude = float(latitude), float(longitude)
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError("Invalid coordinates")
    return {"latitude": latitude, "longitude": longitude,
            "label": str(label), "source": source, "precision": precision}


def open_meteo_lookup(location):
    response = requests.get(OPEN_METEO_URL,
        params={"name": location.split(",")[0].strip(), "count": 10, "language": "en", "format": "json"},
        headers=HEADERS, timeout=5)
    response.raise_for_status()
    # Do not use a fuzzy city match for an unrelated attraction or country.
    parts = [part.strip().casefold() for part in location.split(",")]
    for item in response.json().get("results", []):
        if item.get("name", "").casefold() != parts[0]:
            continue
        qualifiers = {str(item.get(key, "")).casefold()
                      for key in ("country", "country_code", "admin1", "admin2", "admin3", "admin4")}
        if any(part not in qualifiers for part in parts[1:] if part):
            continue
        if item.get("feature_code") == "PCLI":
            precision = "country"
        else:
            precision = "city"
        label = ", ".join(dict.fromkeys(str(item[key]) for key in ("name", "admin1", "country") if item.get(key)))
        return coordinate_result(item["latitude"], item["longitude"], label, "Open-Meteo / GeoNames", precision)
    return None


def nominatim_lookup(location):
    global LAST_REQUEST, NOMINATIM_RETRY_AFTER
    if time.monotonic() < NOMINATIM_RETRY_AFTER:
        return None
    elapsed = time.monotonic() - LAST_REQUEST
    if elapsed < 1.1:
        time.sleep(1.1 - elapsed)
    try:
        response = requests.get(NOMINATIM_URL,
            params={"q": location, "format": "jsonv2", "limit": 1},
            headers=HEADERS, timeout=6)
        response.raise_for_status()
        results = response.json()
        if not results:
            return None
        item = results[0]
        precision = "country" if item.get("addresstype") == "country" else "place"
        return coordinate_result(item["lat"], item["lon"],
            item.get("display_name", location), "Nominatim / OpenStreetMap", precision)
    except requests.RequestException:
        # Avoid repeatedly hitting an unavailable or rate-limiting server.
        NOMINATIM_RETRY_AFTER = time.monotonic() + 60
        return None
    finally:
        LAST_REQUEST = time.monotonic()


def geocode_location(location, *, attraction=False):
    location = location.strip()
    if not location:
        return None
    key = ("attraction:" if attraction else "destination:") + location.casefold()
    # The known country center is usable even without network access.
    if not attraction and location.casefold() in COUNTRY_CENTERS:
        lat, lon, label = COUNTRY_CENTERS[location.casefold()]
        return coordinate_result(lat, lon, label, "World Factbook country center", "country")

    with REQUEST_LOCK:
        # A read-only or temporarily unavailable cache must not disable maps.
        try:
            initialize_cache()
            with sqlite3.connect(CACHE_PATH) as connection:
                cached = connection.execute(
                    "SELECT result FROM geocode_results_v2 WHERE query = ? AND cached_at >= ?",
                    (key, time.time() - 30 * 86400),
                ).fetchone()
            if cached:
                return json.loads(cached[0])
        except (OSError, sqlite3.Error, ValueError):
            pass

        result = None
        providers = (nominatim_lookup,) if attraction else (open_meteo_lookup, nominatim_lookup)
        for provider in providers:
            try:
                result = provider(location)
            except (requests.RequestException, ValueError, KeyError, TypeError):
                result = None
            if result:
                break

        if result:
            try:
                with sqlite3.connect(CACHE_PATH) as connection:
                    connection.execute("INSERT OR REPLACE INTO geocode_results_v2 VALUES (?, ?, ?)",
                                       (key, json.dumps(result), time.time()))
            except (OSError, sqlite3.Error):
                pass
        return result
