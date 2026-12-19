from components.luxe import style_chart
from components.luxe import page_heading
from utils.trip_dates import date_fields, trip_duration, remember_dates, date_range_label, TRANSPORT_MODES
from utils.budget_calculator import extract_itinerary_expenses

import streamlit as st
import pandas as pd
import plotly.express as px
from config.config import PUBLIC_DEMO
from database.db_manager import (
    save_journey,
    update_journey
)
from components.analytics import render_budget_health
from services.groq_service import generate_itinerary
from utils.pdf_exporter import generate_itinerary_pdf
from components.itinerary_timeline import (
    render_itinerary_hero,
    render_timeline
)
def render_trip_planner():

    page_heading('Design your journey', 'Create a personalised itinerary around your destination, interests and budget.')

    with st.form("trip_preferences"):

        col1, col2 = st.columns(2)
        origin = col1.text_input(
            "Departure city / airport",
            value=st.session_state.get("origin", ""),
            placeholder="e.g. Kolkata, India (CCU)",
            help="Enter where your journey actually begins. No GPS permission is required."
        )
        destination = col2.text_input(
            "Destination",
            value=st.session_state.get("destination", ""),
            placeholder="e.g. Kyoto, Japan"
        )
        start_date, end_date = date_fields("planner_dates")
        col1, col2, col3 = st.columns(3)
        budget = col1.number_input("Total budget (INR)", min_value=1000,
            value=max(1000, st.session_state.get("budget", 30000)), step=1000)
        travelers = col2.number_input("Travelers", min_value=1, max_value=20,
            value=st.session_state.get("travelers", 1))
        transport_mode = col3.selectbox("Intercity transport", TRANSPORT_MODES,
            index=TRANSPORT_MODES.index(st.session_state.get("transport_mode", "AI Recommended"))
            if st.session_state.get("transport_mode") in TRANSPORT_MODES else 0)
        st.caption("Budget includes estimated outgoing and return fares for all travelers.")

        interests = st.multiselect(
            "Your interests",
            [
                "Culture",
                "Nature",
                "Adventure",
                "Local Food",
                "Shopping",
                "History",
                "Photography",
                "Nightlife",
                "Relaxation",
                "Hidden Gems",
                "Wildlife",
                "Beaches",
                "Mountains",
                "Architecture"
            ],
            default=st.session_state.get(
                "interests",
                ["Culture", "Nature", "Local Food"]
            )
        )
        

        travel_style = st.selectbox(
            "Travel style",
            [
                "Budget Friendly",
                "Balanced",
                "Luxury",
                "Backpacking",
                "Adventure",
                "Family Friendly",
                "Romantic",
                "Solo Travel"
            ]
        )

        submitted = st.form_submit_button(
            "Generate AI Itinerary",
            type="primary",
            use_container_width=True
        )

    if submitted:
        try:
            days = trip_duration(start_date, end_date)
        except ValueError as exc:
            days = None
            st.warning(str(exc))

        if not origin.strip():
            st.warning("Please enter your departure city or airport.")
        elif not destination.strip():
            st.warning("Please enter a destination.")

        elif days is not None:
            with st.spinner(
                "AtlasMind is designing your personalized journey..."
            ):
                try:
                    itinerary = generate_itinerary(
                        destination=destination.strip(),
                        days=days,
                        budget=budget,
                        travelers=travelers,
                        interests=interests,
                        travel_style=travel_style,
                        origin=origin.strip(),
                        start_date=start_date, end_date=end_date,
                        transport_mode=transport_mode
                    )

                    st.session_state["itinerary"] = itinerary
                    remember_dates(start_date, end_date)
                    st.session_state["origin"] = origin.strip()
                    st.session_state["transport_mode"] = transport_mode
                    for calendar_key in ("luxe_trip_start", "luxe_start_input",
                                         "luxe_calendar_day", "timeline_selected_day"):
                        st.session_state.pop(calendar_key, None)
                    for stale_key in ("geo_center", "geo_destination", "weather_context",
                                      "budget_advice", "budget_advice_context"):
                        st.session_state.pop(stale_key, None)
                    for stale_key in list(st.session_state.keys()):
                        if stale_key.startswith(("bp_", "simulation_")):
                            st.session_state.pop(stale_key, None)

                    st.session_state["trip_budget"] = budget
                    st.session_state["trip_travelers"] = travelers

                    # Save travel preferences for AI Copilot
                    st.session_state["destination"] = destination.strip()
                    st.session_state["days"] = days
                    st.session_state["budget"] = budget
                    st.session_state["travelers"] = travelers
                    st.session_state["interests"] = interests
                    st.session_state["travel_style"] = travel_style

                    # Clear previous itinerary modification history
                    st.session_state.pop("active_journey_id", None)
                    st.session_state.pop("previous_itinerary", None)
                    st.session_state.pop("pending_itinerary", None)
                    st.session_state.pop("revision_comparison", None)
                    st.session_state.pop("revision_source", None)

                    # Clear outdated map data
                    st.session_state.pop("geo_locations", None)

                    # Clear outdated Copilot context
                    st.session_state.pop("copilot_messages", None)
                    st.session_state.pop("copilot_pending_prompt", None)

                    st.success("Your AI itinerary is ready!")

                except Exception:
                    st.error(
                        "Unable to generate your itinerary. "
                        "Please try again."
                    )

    
    
    if "itinerary" in st.session_state:

        itinerary = st.session_state["itinerary"]

        budget = st.session_state["trip_budget"]

        travelers = st.session_state["trip_travelers"]

        if not PUBLIC_DEMO:

            journey_id = st.session_state.get(
                "active_journey_id"
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Save as New Journey",
                    use_container_width=True
                ):

                    try:

                        journey_id = save_journey(
                            itinerary,
                            budget,
                            travelers
                        )

                        st.session_state[
                            "active_journey_id"
                        ] = journey_id

                        st.success(
                            "Journey saved successfully!"
                        )

                    except Exception:

                        st.error("Unable to save journey.")

            with col2:

                if st.button(
                    "Update Saved Journey",
                    disabled=journey_id is None,
                    use_container_width=True
                ):

                    try:

                        update_journey(
                            journey_id,
                            itinerary,
                            budget,
                            travelers
                        )

                        st.success(
                            "Journey updated. "
                            "Previous version preserved!"
                        )

                    except Exception:

                        st.error("Unable to update journey.")

        render_itinerary(
            itinerary,
            budget,
            travelers
        )


def render_itinerary(itinerary, budget, travelers):

    st.divider()

    render_itinerary_hero(itinerary)
    if itinerary.origin:
        st.write(f"**{itinerary.origin} → {itinerary.destination} → {itinerary.origin}**")
    if itinerary.start_date:
        st.caption(date_range_label(itinerary.start_date, itinerary.end_date))
    st.write(itinerary.summary)
    if itinerary.transport_estimate:
        fare = itinerary.transport_estimate
        with st.container(border=True):
            st.subheader("Estimated round-trip fares")
            st.caption(f"{fare.mode} · All {travelers} traveler(s) · AI estimate, not a live quote")
            a, b, c = st.columns(3)
            a.metric("Outbound", f"₹{fare.outbound_fare:,}")
            b.metric("Return", f"₹{fare.return_fare:,}")
            c.metric("Round trip", f"₹{fare.total:,}")
            st.write(fare.notes)
    elif not itinerary.origin:
        st.info("This older itinerary has no departure city or separate fare estimate. Regenerate it to include round-trip fares.")


    total = itinerary.total_estimated_cost
    remaining = budget - total


    with st.expander("Export Travel Guide"):

        if st.button(
            "Prepare PDF Travel Guide",
            key="prepare_trip_pdf"
        ):

            try:

                pdf_data = generate_itinerary_pdf(
                    itinerary,
                    budget,
                    travelers
                )

                st.download_button(
                    label="Download Itinerary PDF",
                    data=pdf_data,
                    file_name="AtlasMind_Travel_Guide.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

            except Exception:

                st.error(
                    "Unable to generate the PDF."
                )


    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Duration",
        f"{itinerary.duration} Days"
    )

    col2.metric(
        "Travelers",
        travelers
    )

    col3.metric(
        "Estimated Cost",
        f"₹{total:,}"
    )

    col4.metric(
        "Remaining Budget",
        f"₹{remaining:,}"
    )

    st.progress(min(total / budget, 1.0))

    if remaining >= 0:
        st.success("Your estimated trip is within budget!")
    else:
        st.warning(
            f"Estimated budget exceeded by ₹{abs(remaining):,}"
        )

    st.caption(
        "AI-generated estimates. Actual prices, availability "
        "and travel conditions may vary."
    )

    itinerary_tab, budget_tab, food_tab, tips_tab = st.tabs(
        [
            "Itinerary",
            "Budget Analytics",
            "Local Food",
            "Travel Tips"
        ]
    )

    with itinerary_tab:

        render_timeline(itinerary)

    with budget_tab:

        render_budget_health(
            total=itinerary.total_estimated_cost,
            budget=budget,
            travelers=travelers,
            days=itinerary.duration
        )

        render_budget_chart(itinerary)

        st.subheader("Budget exclusions")

        for exclusion in itinerary.budget_exclusions:
            st.write(f"• {exclusion}")

    with food_tab:

        st.subheader("Must-try local cuisine")

        for food in itinerary.local_food:
            st.info(food)

    with tips_tab:

        st.subheader("Smart travel recommendations")

        for tip in itinerary.travel_tips:
            st.write(f"• {tip}")


def render_budget_chart(itinerary):

    expenses = extract_itinerary_expenses(itinerary)

    df = pd.DataFrame(
        {
            "Category": list(expenses.keys()),
            "Cost": list(expenses.values())
        }
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            df,
            names="Category",
            values="Cost",
            hole=0.55,
            title="Expense Distribution",
            color_discrete_sequence=[
                "#D4B483",
                "#659B83",
                "#A77B50",
                "#9BAE9C",
                "#B58C81",
                "#58736A",
                "#E1D5BD"
            ]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with col2:

        daily_df = pd.DataFrame(
            {
                "Day": [
                    f"Day {day.day}"
                    for day in itinerary.days
                ],
                "Cost": [
                    day.total_cost
                    for day in itinerary.days
                ]
            }
        )

        fig = px.bar(
            daily_df,
            x="Day",
            y="Cost",
            title="Daily Estimated Expenses",
            color_discrete_sequence=["#659B83"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )
