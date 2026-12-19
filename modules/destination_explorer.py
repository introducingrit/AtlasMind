
import streamlit as st
import calendar

from services.groq_service import recommend_destinations
from components.destination_card import render_destination_card

def render_destination_explorer():

    
    st.html("""
<div class="discovery-hero">

    <div class="atlas-eyebrow">
        ✦ ATLASMIND DISCOVERY ENGINE
    </div>

    <h1>Find your next escape.</h1>

    <p>
        Discover extraordinary destinations tailored
        to your budget, interests and travel personality.
        Your next adventure begins here.
    </p>

</div>
""")


    with st.form("destination_discovery"):

        origin = st.text_input(
            "📍 Departure city",
            placeholder="e.g. Kolkata, India"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            budget = st.number_input(
                "💰 Total budget (INR)",
                min_value=5000,
                value=75000,
                step=5000
            )

        with col2:
            days = st.number_input(
                "📅 Trip duration",
                min_value=1,
                max_value=14,
                value=5
            )

        with col3:
            travelers = st.number_input(
                "👥 Travelers",
                min_value=1,
                max_value=20,
                value=1
            )

        col1, col2 = st.columns(2)

        with col1:
            travel_type = st.selectbox(
                "✈️ Travel category",
                [
                    "International",
                    "Domestic",
                    "Both"
                ]
            )

        with col2:
            month = st.selectbox(
                "🗓️ Travel month",
                list(calendar.month_name)[1:]
            )

        interests = st.multiselect(
            "✨ What inspires you?",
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
            "🔮 Discover My Destinations",
            use_container_width=True
        )

    if submitted:

        if not origin.strip():
            st.warning("Please enter your departure city.")

        elif not interests:
            st.warning("Please select at least one interest.")

        else:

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
                        origin=origin.strip()
                    )

                    st.session_state["destination_results"] = results

                    st.session_state["discovery_preferences"] = {
                        "budget": budget,
                        "days": days,
                        "travelers": travelers,
                        "interests": interests,
                        "origin": origin,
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

    st.session_state["days"] = preferences["days"]
    st.session_state["budget"] = preferences["budget"]
    st.session_state["travelers"] = preferences["travelers"]
    st.session_state["interests"] = preferences["interests"]

    st.session_state["navigation"] = "🧭 AI Trip Planner"


def render_premium_results(results, preferences):

    st.divider()

    st.subheader("✨ Your Personalized Destinations")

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

def render_destination_results(results, preferences):

    st.divider()

    st.header("✨ Your Personalized Matches")

    st.write(results.summary)

    st.caption(
        "Match scores are AI-generated heuristics. "
        "Costs and seasonal conditions are estimates, "
        "not verified live information."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Destinations Found",
        len(results.destinations)
    )

    col2.metric(
        "Highest Match",
        f"{max(d.match_score for d in results.destinations)}%"
    )

    col3.metric(
        "Your Budget",
        f"₹{preferences['budget']:,}"
    )

    st.write("")

    for index in range(0, len(results.destinations), 2):

        columns = st.columns(2)

        destinations = results.destinations[index:index + 2]

        for offset, destination in enumerate(destinations):

            with columns[offset]:

                with st.container(border=True):

                    if index + offset == 0:
                        st.caption("🏆 TOP AI MATCH")

                    st.subheader(
                        f"📍 {destination.name}, "
                        f"{destination.country}"
                    )

                    st.caption(destination.travel_category)

                    st.write(destination.description)

                    st.markdown(
                        f"**🎯 Preference Match: "
                        f"{destination.match_score}%**"
                    )

                    st.progress(
                        destination.match_score / 100
                    )

                    st.metric(
                        "Estimated Trip Cost",
                        f"₹{destination.estimated_min_cost:,}"
                        f" – ₹{destination.estimated_max_cost:,}"
                    )

                    if (
                        destination.estimated_max_cost
                        <= preferences["budget"]
                    ):
                        st.success("Estimated within budget")

                    elif (
                        destination.estimated_min_cost
                        <= preferences["budget"]
                    ):
                        st.warning("May exceed budget")

                    else:
                        st.warning("Estimated above budget")

                    st.markdown(
                        f"**📅 Recommended duration:** "
                        f"{destination.recommended_days} days"
                    )

                    st.markdown(
                        f"**🌤️ Suggested season:** "
                        f"{destination.best_time_to_visit}"
                    )

                    with st.expander("📸 Top attractions"):

                        for highlight in destination.highlights:
                            st.write(f"• {highlight}")

                    with st.expander("💡 Why this destination?"):

                        for reason in destination.reasons_to_visit:
                            st.write(f"• {reason}")

                    st.button(
                        "🚀 Plan This Trip",
                        key=f"plan_destination_{index + offset}",
                        use_container_width=True,
                        on_click=select_destination,
                        args=(destination, preferences)
                    )
