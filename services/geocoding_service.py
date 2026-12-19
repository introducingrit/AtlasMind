
import requests
import sqlite3
import time
import threading

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

CACHE_PATH = BASE_DIR / "database" / "geocoding_cache.db"

NOMINATIM_URL = (
    "https://nominatim.openstreetmap.org/search"
)

REQUEST_LOCK = threading.Lock()
LAST_REQUEST = 0.0


def initialize_cache():

    CACHE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with sqlite3.connect(CACHE_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS geocoding_cache (
                query TEXT PRIMARY KEY,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL
            )
        """)


def geocode_location(location):

    global LAST_REQUEST

    location = location.strip()

    if not location:
        return None

    initialize_cache()

    cache_key = location.casefold()

    with REQUEST_LOCK:

        with sqlite3.connect(CACHE_PATH) as connection:

            cached = connection.execute(
                """
                SELECT latitude, longitude
                FROM geocoding_cache
                WHERE query = ?
                """,
                (cache_key,)
            ).fetchone()

        if cached:
            return {
                "latitude": cached[0],
                "longitude": cached[1]
            }

        elapsed = time.monotonic() - LAST_REQUEST

        if elapsed < 1.1:
            time.sleep(1.1 - elapsed)

        try:

            response = requests.get(
                NOMINATIM_URL,
                params={
                    "q": location,
                    "format": "jsonv2",
                    "limit": 1
                },
                headers={
                    "User-Agent": (
                        "AtlasMind-StudentTravelPlanner/1.0"
                    )
                },
                timeout=15
            )

            response.raise_for_status()

            results = response.json()

        finally:

            LAST_REQUEST = time.monotonic()

        if not results:
            return None

        latitude = float(results[0]["lat"])
        longitude = float(results[0]["lon"])

        with sqlite3.connect(CACHE_PATH) as connection:

            connection.execute(
                """
                INSERT OR REPLACE INTO geocoding_cache
                VALUES (?, ?, ?)
                """,
                (
                    cache_key,
                    latitude,
                    longitude
                )
            )

        return {
            "latitude": latitude,
            "longitude": longitude
        }
