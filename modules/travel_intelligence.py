from components.luxe import style_chart
from components.luxe import page_heading

import streamlit as st
import pandas as pd
from urllib.parse import quote
import plotly.graph_objects as go

from utils.trip_dates import day_label

from services.geocoding_service import geocode_location, coordinate_result

from services.weather_service import (
    get_weather,
    get_weather_description
)

from utils.map_builder import build_itinerary_map

from utils.weather_advisor import generate_weather_advice


def render_travel_intelligence():

    page_heading('Maps & Weather', 'Explore your destination, itinerary locations and the latest available forecast.')

    itinerary = st.session_state.get("itinerary")

    default_destination = (
        itinerary.destination
        if itinerary is not None
        else ""
    )

    destination = st.text_input(
        "Explore destination",
        value=default_destination,
        placeholder="e.g. Kyoto, Japan"
    )

    if st.button("Analyze Destination", use_container_width=True):
        if not destination.strip():
            st.warning("Enter a destination.")
        else:
            for key in ("geo_center", "geo_destination", "geo_locations", "weather_context"):
                st.session_state.pop(key, None)
            with st.spinner("Locating your destination..."):
                center = geocode_location(destination)
            if center:
                st.session_state["geo_center"] = center
                st.session_state["geo_destination"] = destination.strip()
            else:
                st.warning("No matching location found or lookup services unavailable. Try a city and country, or enter coordinates below.")
                st.link_button("Search in OpenStreetMap", "https://www.openstreetmap.org/search?query=" + quote(destination.strip()))

    with st.expander("Enter map coordinates manually"):
        st.caption("Use coordinates from a map if automatic search is unavailable.")
        with st.form("manual_map_center"):
            a, b = st.columns(2)
            lat = a.number_input("Latitude", min_value=-90.0, max_value=90.0, value=None, format="%.5f")
            lon = b.number_input("Longitude", min_value=-180.0, max_value=180.0, value=None, format="%.5f")
            if st.form_submit_button("Show coordinates on map"):
                if lat is None or lon is None:
                    st.warning("Enter both latitude and longitude.")
                else:
                    label = destination.strip() or "Manual coordinates"
                    st.session_state["geo_center"] = coordinate_result(lat, lon, label, "Manual coordinates")
                    st.session_state["geo_destination"] = label
                    st.session_state.pop("geo_locations", None)
                    st.session_state.pop("weather_context", None)

    if "geo_center" not in st.session_state:
        return

    center = st.session_state["geo_center"]
    selected_destination = st.session_state["geo_destination"]

    st.divider()

    st.header(center.get("label", selected_destination))
    st.caption(f"Location source: {center.get('source', 'Cached coordinates')}")
    if center.get("precision") == "country":
        st.info("This is a representative country center. Search for a city for more useful local weather and sightseeing results.")

    col1, col2 = st.columns(2)

    col1.metric(
        "Latitude",
        f"{center['latitude']:.4f}"
    )

    col2.metric(
        "Longitude",
        f"{center['longitude']:.4f}"
    )

    map_tab, weather_tab = st.tabs(
        [
            "Interactive Maps",
            "Weather Intelligence"
        ]
    )

    with map_tab:

        render_map_section(
            center,
            itinerary,
            selected_destination
        )

    with weather_tab:

        render_weather_section(center)


def render_map_section(
    center,
    itinerary,
    destination
):

    st.subheader("Explore Your Journey")

    if itinerary is not None and (
        itinerary.destination.casefold().strip()
        == destination.casefold().strip()
    ):

        selected_day = st.selectbox(
            "Choose itinerary day",
            [0] + [day.day for day in itinerary.days],
            format_func=lambda day: "All Days" if day == 0 else day_label(itinerary, day)
        )

        show_connections = st.checkbox(
            "Show visit sequence",
            value=True
        )

        if st.button(
            "Locate Itinerary Attractions"
        ):

            locations = []
            unresolved = []

            progress = st.progress(0)

            activities = [
                (day.day, activity)
                for day in itinerary.days
                for activity in day.activities
                if activity.category == "sightseeing" and (selected_day == 0 or day.day == selected_day)
            ]

            # Limit public geocoder traffic; search more by selecting a different day.
            if len(activities) > 5:
                st.caption("Up to five attractions per lookup. Select individual days to locate more.")
            activities = activities[:5]

            for index, (day, activity) in enumerate(
                activities
            ):

                query = (
                    f"{activity.location}, "
                    f"{destination}"
                )

                try:

                    coordinates = geocode_location(query, attraction=True)

                    if coordinates:

                        locations.append({
                            "day": day,
                            "name": activity.name,
                            "location": activity.location,
                            "time": activity.time,
                            "cost": activity.estimated_cost,
                            **coordinates
                        })

                    else:

                        unresolved.append(activity.name)

                except Exception:

                    unresolved.append(activity.name)

                progress.progress(
                    (index + 1) / len(activities)
                )

            progress.empty()

            existing = st.session_state.get("geo_locations", [])
            merged = {(item["day"], item["name"], item["time"]): item for item in existing}
            merged.update({(item["day"], item["name"], item["time"]): item for item in locations})
            st.session_state["geo_locations"] = list(merged.values())

            if unresolved:

                st.warning(
                    "Some locations could not be resolved: "
                    + ", ".join(unresolved)
                )

        locations = st.session_state.get(
            "geo_locations", []
        )

        if selected_day != 0:

            day_number = selected_day

            locations = [
                location
                for location in locations
                if location["day"] == day_number
            ]

    else:

        locations = []
        show_connections = False

        st.info(
            "Generate an itinerary for this destination "
            "to display its attractions."
        )

    travel_map = build_itinerary_map(
        center,
        locations,
        show_connections
    )

    if hasattr(st, "iframe"):
        st.iframe(travel_map, height=550)
    else:
        # Compatible with Streamlit releases before st.iframe.
        from streamlit.components.v1 import html as leaflet_html
        leaflet_html(travel_map, height=550, scrolling=False)
    st.link_button("Open in OpenStreetMap",
        f"https://www.openstreetmap.org/?mlat={center['latitude']}&mlon={center['longitude']}#map={5 if center.get('precision') == 'country' else 12}/{center['latitude']}/{center['longitude']}")
    st.caption(
        "Map data © OpenStreetMap contributors. "
        "Coordinates are automatically resolved and "
        "may require verification. Dashed lines show "
        "visit order, not navigable routes."
    )


def render_weather_section(center):

    st.subheader("Current Weather")

    try:

        weather = get_weather(
            center["latitude"],
            center["longitude"]
        )

        current = weather["current"]

        st.session_state["weather_context"] = {
            "destination": st.session_state.get(
                "geo_destination"
            ),
            "timezone": weather.get("timezone"),
            "current": current,
            "daily": weather.get("daily", {})
        }

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Temperature",
            f"{current['temperature_2m']} °C"
        )

        col2.metric(
            "Feels Like",
            f"{current['apparent_temperature']} °C"
        )

        col3.metric(
            "Humidity",
            f"{current['relative_humidity_2m']}%"
        )

        col4.metric(
            "Wind Speed",
            f"{current['wind_speed_10m']} km/h"
        )

        st.info(
            get_weather_description(
                current["weather_code"]
            )
        )

        st.caption(
            f"Weather timestamp: {current['time']} "
            f"({weather['timezone']})"
        )

        st.subheader("7-Day Weather Forecast")

        daily = weather["daily"]

        df = pd.DataFrame({
            "Date": daily["time"],
            "Maximum": daily["temperature_2m_max"],
            "Minimum": daily["temperature_2m_min"],
            "Rain Probability": (
                daily["precipitation_probability_max"]
            ),
            "Condition": [
                get_weather_description(code)
                for code in daily["weather_code"]
            ]
        })

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=df["Date"],
                y=df["Maximum"],
                mode="lines+markers",
                name="Maximum °C",
                line={
                    "color": "#D4B483",
                    "width": 3
                }
            )
        )

        fig.add_trace(
            go.Scatter(
                x=df["Date"],
                y=df["Minimum"],
                mode="lines+markers",
                name="Minimum °C",
                line={
                    "color": "#83B29A",
                    "width": 3
                }
            )
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            title="Temperature Forecast",
            hovermode="x unified"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        st.dataframe(
            df,
            hide_index=True,
            use_container_width=True
        )

        st.subheader("Weather-Aware Travel Advice")

        recommendations = generate_weather_advice(
            current
        )

        for recommendation in recommendations:

            st.info(recommendation)

        st.caption(
            "Weather data provided by Open-Meteo. "
            "Forecasts may change. Recommendations "
            "reflect current conditions, not necessarily "
            "your future travel dates."
        )

    except Exception:

        st.error(
            "Weather information is currently unavailable. "
            "Please try again later."
        )
