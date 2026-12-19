
import streamlit as st


def get_travel_context():

    context = {}

    itinerary = st.session_state.get("itinerary")

    if itinerary is not None:

        context["itinerary"] = (
            itinerary.model_dump(mode="json")
        )

    context["preferences"] = {
        "origin": itinerary.origin if itinerary else st.session_state.get("origin", ""),
        "start_date": str(itinerary.start_date) if itinerary and itinerary.start_date else None,
        "end_date": str(itinerary.end_date) if itinerary and itinerary.end_date else None,
        "transport_mode": itinerary.transport_mode if itinerary else st.session_state.get("transport_mode", "AI Recommended"),
        "destination": st.session_state.get(
            "destination", ""
        ),
        "days": st.session_state.get(
            "days", 3
        ),
        "budget": st.session_state.get(
            "trip_budget",
            st.session_state.get("budget", 30000)
        ),
        "travelers": st.session_state.get(
            "trip_travelers",
            st.session_state.get("travelers", 1)
        ),
        "interests": st.session_state.get(
            "interests", []
        )
    }

    budget_categories = [
        "Accommodation",
        "Food",
        "Transport",
        "Round-trip fares",
        "Sightseeing",
        "Shopping",
        "Other",
        "Miscellaneous"
    ]

    expenses = {}

    for category in budget_categories:

        key = f"bp_{category}"

        if key in st.session_state:

            expenses[category] = (
                st.session_state[key]
            )

    if expenses:

        context["budget_planner"] = {
            "budget": st.session_state.get(
                "bp_budget", 30000
            ),
            "expenses": expenses,
            "total_expenses": sum(
                expenses.values()
            ),
            "reserve_percentage": (
                st.session_state.get(
                    "bp_reserve", 10
                )
            )
        }

    if "geo_destination" in st.session_state:

        context["analyzed_destination"] = (
            st.session_state["geo_destination"]
        )

    if "weather_context" in st.session_state:

        context["weather"] = (
            st.session_state["weather_context"]
        )

    return context
