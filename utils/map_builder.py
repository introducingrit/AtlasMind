
import folium

from html import escape
from folium.plugins import Fullscreen


DAY_COLORS = [
    "darkgreen",
    "orange",
    "green",
    "darkred",
    "blue",
    "darkblue",
    "cadetblue"
]


def build_itinerary_map(
    center,
    locations,
    show_connections=True
):

    travel_map = folium.Map(
        location=[
            center["latitude"],
            center["longitude"]
        ],
        zoom_start=12,
        tiles="OpenStreetMap",
        control_scale=True
    )

    # Destination marker
    folium.Marker(
        location=[
            center["latitude"],
            center["longitude"]
        ],
        tooltip="Selected Destination",
        icon=folium.Icon(
            color="darkgreen",
            icon="globe"
        )
    ).add_to(travel_map)

    # Fullscreen control
    Fullscreen().add_to(travel_map)

    grouped_locations = {}

    for location in locations:

        day = location["day"]

        grouped_locations.setdefault(
            day, []
        ).append(location)

    all_coordinates = []

    for day, activities in grouped_locations.items():

        color = DAY_COLORS[
            (day - 1) % len(DAY_COLORS)
        ]

        day_layer = folium.FeatureGroup(
            name=f"Day {day}"
        )

        coordinates = []

        for activity in activities:

            point = [
                activity["latitude"],
                activity["longitude"]
            ]

            coordinates.append(point)
            all_coordinates.append(point)

            name = escape(str(activity["name"]))
            place = escape(str(activity["location"]))
            time = escape(str(activity["time"]))

            popup = f"""
                <div style="width:220px">
                    <h4>{name}</h4>
                    <b>Day:</b> {day}<br>
                    <b>Time:</b> {time}<br>
                    <b>Location:</b> {place}<br>
                    <b>Estimated cost:</b>
                    INR {activity['cost']:,}
                </div>
            """

            folium.Marker(
                location=point,
                popup=folium.Popup(
                    popup,
                    max_width=300
                ),
                tooltip=name,
                icon=folium.Icon(
                    color=color,
                    icon="map-marker"
                )
            ).add_to(day_layer)

        if show_connections and len(coordinates) > 1:

            folium.PolyLine(
                coordinates,
                color=color,
                weight=3,
                opacity=0.8,
                dash_array="8, 8",
                tooltip=f"Day {day} visit sequence"
            ).add_to(day_layer)

        day_layer.add_to(travel_map)

    if len(all_coordinates) > 1:

        travel_map.fit_bounds(all_coordinates)

    elif len(all_coordinates) == 1:

        travel_map.location = all_coordinates[0]

    folium.LayerControl().add_to(travel_map)

    return travel_map
