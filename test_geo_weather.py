
from services.geocoding_service import geocode_location

from services.weather_service import (
    get_weather,
    get_weather_description
)


try:

    location = geocode_location("Kyoto, Japan")

    assert location is not None

    print("\n===== GEOCODING TEST =====\n")

    print("Latitude:", location["latitude"])
    print("Longitude:", location["longitude"])

    assert -90 <= location["latitude"] <= 90
    assert -180 <= location["longitude"] <= 180

    weather = get_weather(
        location["latitude"],
        location["longitude"]
    )

    current = weather["current"]

    print("\n===== WEATHER TEST =====\n")

    print("Temperature:", current["temperature_2m"])

    print("Humidity:", current["relative_humidity_2m"])

    print("Wind Speed:", current["wind_speed_10m"])

    print(
        "Condition:",
        get_weather_description(
            current["weather_code"]
        )
    )

    print("Forecast dates:", weather["daily"]["time"])

    assert len(weather["daily"]["time"]) == 7

    print("\nAll GeoSpatial and Weather tests passed!")

except Exception as e:

    print("Test failed:", e)
