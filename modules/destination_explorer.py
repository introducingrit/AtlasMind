
import streamlit as st
from utils.trip_dates import date_fields, trip_duration, remember_dates

from services.groq_service import recommend_destinations
from components.destination_card import render_destination_card

def render_destination_explorer():

    
    st.html("""
<div class="discovery-hero">

    <div class="atlas-eyebrow">
        Destination discovery
    </div>

    <h1>Find your next escape.</h1>

    <p>
        Discover destinations tailored to your budget, interests and travel preferences.
    </p>

</div>
""")


    with st.form("destination_discovery"):

        origin = st.text_input(
            "Departure city",
            value=st.session_state.get("origin", ""),
            placeholder="e.g. Kolkata, India"
        )

        start_date, end_date = date_fields("discovery_dates", default_days=5)
        col1, col2 = st.columns(2)
        budget = col1.number_input("Total budget (INR)", min_value=5000,
            value=75000, step=5000)
        travelers = col2.number_input("Travelers", min_value=1, max_value=20, value=1)
        travel_type = st.selectbox("Travel category", ["International", "Domestic", "Both"])

        interests = st.multiselect(
            "What inspires you?",
            [
                "Nature",
                "Culture",
                "Photography",
                "Adventure",
                "Local Food",
                "History",
                "Beaches",
                "Mountains",
                "Wildlife",
                "Shopping",
                "Nightlife",
                "Relaxation",
                "Hidden Gems",
                "Architecture"
            ],
            default=[
                "Nature",
                "Culture",
                "Photography"
            ]
        )

        submitted = st.form_submit_button(
            "Discover My Destinations",
            use_container_width=True
        )

    if submitted:
        try:
            days = trip_duration(start_date, end_date)
        except ValueError as exc:
            days = None
            st.warning(str(exc))
        month = start_date.strftime("%B")

        if not origin.strip():
            st.warning("Please enter your departure city.")

        elif not interests:
            st.warning("Please select at least one interest.")

        elif days is not None:

            with st.spinner(
                "AtlasMind is exploring the world for you..."
            ):

                try:
                    results = recommend_destinations(
                        budget=budget,
                        days=days,
                        travelers=travelers,
                        interests=interests,
                        travel_type=travel_type,
                        month=month,
                        origin=origin.strip(), start_date=start_date, end_date=end_date
                    )

                    st.session_state["destination_results"] = results
                    st.session_state["origin"] = origin.strip()
                    remember_dates(start_date, end_date)

                    st.session_state["discovery_preferences"] = {
                        "budget": budget,
                        "days": days,
                        "travelers": travelers,
                        "interests": interests,
                        "origin": origin.strip(),
                        "start_date": start_date,
                        "end_date": end_date,
                        "month": month
                    }

                    st.success(
                        "Your personalized destinations are ready!"
                    )

                except Exception:
                    st.error(
                        "Unable to discover destinations. "
                        "Please try again."
                    )

    if "destination_results" in st.session_state:

        render_premium_results(
            st.session_state["destination_results"],
            st.session_state["discovery_preferences"]
        )


def select_destination(destination, preferences):

    st.session_state["destination"] = (
        f"{destination.name}, {destination.country}"
    )

    st.session_state["origin"] = preferences["origin"]
    if preferences.get("start_date"):
        remember_dates(preferences["start_date"], preferences["end_date"])
    st.session_state["days"] = preferences["days"]
    st.session_state["budget"] = preferences["budget"]
    st.session_state["travelers"] = preferences["travelers"]
    st.session_state["interests"] = preferences["interests"]

    st.session_state["navigation"] = "🧭 AI Trip Planner"


def render_premium_results(results, preferences):

    st.divider()

    st.subheader("Your Personalized Destinations")

    st.write(results.summary)

    destinations = list(results.destinations)

    if not destinations:

        st.info("No destinations were found.")

        return

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Destinations discovered",
        len(destinations)
    )

    col2.metric(
        "Highest AI match",
        f"{max(d.match_score for d in destinations)}%"
    )

    col3.metric(
        "Lowest estimated budget",
        f"₹{min(d.estimated_min_cost for d in destinations):,}"
    )

    st.caption(
        "Match scores are AI-generated compatibility "
        "estimates, not measured probabilities. "
        "Travel costs are indicative estimates."
    )

    sort_by = st.selectbox(
        "Sort destinations",
        [
            "Best AI Match",
            "Lowest Estimated Budget",
            "Highest Estimated Budget",
            "Shortest Recommended Duration",
            "Destination Name"
        ],
        key="destination_sort"
    )

    if sort_by == "Best AI Match":

        destinations.sort(
            key=lambda d: d.match_score,
            reverse=True
        )

    elif sort_by == "Lowest Estimated Budget":

        destinations.sort(
            key=lambda d: d.estimated_min_cost
        )

    elif sort_by == "Highest Estimated Budget":

        destinations.sort(
            key=lambda d: d.estimated_max_cost,
            reverse=True
        )

    elif sort_by == "Shortest Recommended Duration":

        destinations.sort(
            key=lambda d: d.recommended_days
        )

    elif sort_by == "Destination Name":

        destinations.sort(
            key=lambda d: d.name.casefold()
        )

    layout = st.radio(
        "Display layout",
        ["Grid View", "Full Width"],
        horizontal=True,
        key="destination_layout"
    )

    st.divider()

    columns_per_row = (
        2 if layout == "Grid View" else 1
    )

    for start in range(
        0,
        len(destinations),
        columns_per_row
    ):

        columns = st.columns(columns_per_row)

        for offset, (column, destination) in enumerate(
            zip(
                columns,
                destinations[
                    start:start + columns_per_row
                ]
            )
        ):

            with column:

                render_destination_card(
                    destination=destination,
                    preferences=preferences,
                    on_select=select_destination,
                    card_id=start + offset
                )

