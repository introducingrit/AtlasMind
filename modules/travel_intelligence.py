from components.luxe import style_chart
from components.luxe import page_heading

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from streamlit_folium import st_folium

from services.geocoding_service import geocode_location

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

    if st.button(
        "Analyze Destination",
        use_container_width=True
    ):

        if not destination.strip():

            st.warning("Enter a destination.")

        else:

            with st.spinner(
                "Locating your destination..."
            ):

                try:

                    center = geocode_location(
                        destination
                    )

                    if center is None:

                        st.warning(
                            "Destination could not be located."
                        )

                    else:

                        st.session_state["geo_center"] = center

                        st.session_state["geo_destination"] = (
                            destination
                        )

                        st.session_state.pop(
                            "geo_locations", None
                        )

                except Exception:

                    st.error(
                        "Geocoding service unavailable. "
                        "Please try again later."
                    )

    if "geo_center" not in st.session_state:
        return

    center = st.session_state["geo_center"]

    selected_destination = (
        st.session_state["geo_destination"]
    )

    st.divider()

    st.header(f"{selected_destination}")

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
            ["All Days"] + [
                f"Day {day.day}"
                for day in itinerary.days
            ]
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
                if activity.category == "sightseeing"
            ]

            # Limit external requests for this prototype.
            activities = activities[:15]

            for index, (day, activity) in enumerate(
                activities
            ):

                query = (
                    f"{activity.location}, "
                    f"{destination}"
                )

                try:

                    coordinates = geocode_location(query)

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

            st.session_state["geo_locations"] = locations

            if unresolved:

                st.warning(
                    "Some locations could not be resolved: "
                    + ", ".join(unresolved)
                )

        locations = st.session_state.get(
            "geo_locations", []
        )

        if selected_day != "All Days":

            day_number = int(
                selected_day.split()[-1]
            )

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

    st_folium(
        travel_map,
        height=550,
        use_container_width=True,
        returned_objects=[],
        key="atlasmind_map"
    )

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
