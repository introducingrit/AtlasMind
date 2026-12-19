
def generate_weather_advice(current):

    recommendations = []

    temperature = current["temperature_2m"]

    humidity = current["relative_humidity_2m"]

    wind_speed = current["wind_speed_10m"]

    code = current["weather_code"]

    if temperature >= 32:

        recommendations.append(
            "High temperatures: carry water, "
            "use sun protection and take regular breaks."
        )

    elif temperature <= 10:

        recommendations.append(
            "Cold conditions: pack warm clothing "
            "and dress in layers."
        )

    else:

        recommendations.append(
            "Moderate temperatures may be suitable "
            "for outdoor sightseeing."
        )

    if code in [
        51, 53, 55, 56, 57,
        61, 63, 65, 66, 67,
        80, 81, 82
    ]:

        recommendations.append(
            "Rain expected: carry waterproof clothing "
            "and consider indoor alternatives."
        )

    if code in [95, 96, 99]:

        recommendations.append(
            "Thunderstorms indicated: avoid exposed "
            "outdoor activities and check official alerts."
        )

    if code in [45, 48]:

        recommendations.append(
            "Fog may reduce visibility. "
            "Allow additional travel time."
        )

    if humidity >= 80:

        recommendations.append(
            "High humidity: stay hydrated and "
            "wear breathable clothing."
        )

    if wind_speed >= 35:

        recommendations.append(
            "Strong winds: check local conditions "
            "before outdoor or coastal activities."
        )

    return recommendations
