from components.luxe import page_heading

import streamlit as st

from modules.schemas import Itinerary
from utils.trip_dates import remember_dates, date_range_label

from database.db_manager import (
    get_all_journeys,
    toggle_favorite,
    delete_journey,
    get_journey_versions
)

from utils.pdf_exporter import (
    generate_itinerary_pdf
)


def load_saved_journey(journey):

    itinerary = Itinerary.model_validate_json(
        journey["itinerary_json"]
    )

    for key in [
        "luxe_trip_start",
        "luxe_start_input",
        "luxe_calendar_day",
        "timeline_selected_day",
        "previous_itinerary",
        "pending_itinerary",
        "revision_comparison",
        "revision_source",
        "geo_locations",
        "geo_center",
        "geo_destination",
        "weather_context",
        "copilot_messages",
        "copilot_pending_prompt",
        "budget_advice",
        "budget_advice_context",
        "interests",
        "travel_style"
    ]:

        st.session_state.pop(key, None)

    for key in list(st.session_state.keys()):

        if key.startswith("bp_"):
            st.session_state.pop(key, None)

    st.session_state["itinerary"] = itinerary

    st.session_state["trip_budget"] = journey["budget"]

    st.session_state["trip_travelers"] = journey["travelers"]

    st.session_state["active_journey_id"] = journey["id"]

    st.session_state["destination"] = itinerary.destination
    st.session_state["origin"] = itinerary.origin
    st.session_state["transport_mode"] = itinerary.transport_mode
    remember_dates(itinerary.start_date, itinerary.end_date)

    st.session_state["days"] = itinerary.duration

    st.session_state["budget"] = journey["budget"]

    st.session_state["travelers"] = journey["travelers"]

    st.session_state["navigation"] = "🧭 AI Trip Planner"


def render_my_journeys():

    page_heading('My Journeys', 'Your personal collection of extraordinary escapes.')

    journeys = get_all_journeys()

    if not journeys:

        st.info(
            "No saved journeys yet. Generate an itinerary "
            "and click Save as New Journey."
        )

        return

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Saved Journeys",
        len(journeys)
    )

    col2.metric(
        "Favorites",
        sum(j["favorite"] for j in journeys)
    )

    col3.metric(
        "Travel Days",
        sum(j["duration"] for j in journeys)
    )

    col4.metric(
        "Estimated Trip Costs",
        f"₹{sum(j['estimated_cost'] for j in journeys):,}"
    )

    st.divider()

    search = st.text_input(
        "Search journeys",
        placeholder="Search by destination..."
    )

    col1, col2 = st.columns(2)

    with col1:

        filter_option = st.selectbox(
            "Filter",
            ["All Journeys", "Favorites"]
        )

    with col2:

        sort_option = st.selectbox(
            "Sort by",
            [
                "Recently Updated",
                "Destination",
                "Lowest Cost",
                "Highest Cost"
            ]
        )

    filtered = [
        journey
        for journey in journeys
        if search.casefold()
        in journey["destination"].casefold()
    ]

    if filter_option == "Favorites":

        filtered = [
            journey
            for journey in filtered
            if journey["favorite"]
        ]

    if sort_option == "Destination":

        filtered.sort(
            key=lambda j: j["destination"].casefold()
        )

    elif sort_option == "Lowest Cost":

        filtered.sort(
            key=lambda j: j["estimated_cost"]
        )

    elif sort_option == "Highest Cost":

        filtered.sort(
            key=lambda j: j["estimated_cost"],
            reverse=True
        )

    if not filtered:

        st.warning("No matching journeys found.")

        return

    st.subheader(
        f"Your Travel Collection ({len(filtered)})"
    )

    for journey in filtered:

        render_journey_card(journey)


def render_journey_card(journey):

    journey_id = journey["id"]

    with st.container(border=True):

        col1, col2 = st.columns([5, 1])

        with col1:

            st.subheader(
                f"{journey['destination']}"
            )

            st.caption(
                f"Saved: {journey['created_at']} UTC"
            )

        with col2:

            st.button(
                "❤️" if journey["favorite"] else "🤍",
                key=f"favorite_{journey_id}",
                on_click=toggle_favorite,
                args=(journey_id,)
            )

        try:
            itinerary = Itinerary.model_validate_json(journey["itinerary_json"])
            if itinerary.origin:
                st.caption(f"From {itinerary.origin}")
            if itinerary.start_date:
                st.caption(date_range_label(itinerary.start_date, itinerary.end_date))
        except ValueError:
            pass

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Duration",
            f"{journey['duration']} days"
        )

        col2.metric(
            "Travelers",
            journey["travelers"]
        )

        col3.metric(
            "Estimated Cost",
            f"₹{journey['estimated_cost']:,}"
        )

        utilization = (
            journey["estimated_cost"] / journey["budget"]
        )

        st.progress(
            min(max(utilization, 0), 1.0)
        )

        st.caption(
            f"Budget utilization: {utilization * 100:.1f}%"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.button(
                "Open Journey",
                key=f"open_{journey_id}",
                on_click=load_saved_journey,
                args=(journey,),
                use_container_width=True
            )

        with col2:

            if st.button(
                "Prepare PDF",
                key=f"pdf_{journey_id}",
                use_container_width=True
            ):

                try:

                    itinerary = Itinerary.model_validate_json(
                        journey["itinerary_json"]
                    )

                    pdf_data = generate_itinerary_pdf(
                        itinerary,
                        journey["budget"],
                        journey["travelers"]
                    )

                    st.download_button(
                        "Download PDF",
                        data=pdf_data,
                        file_name=f"AtlasMind_{journey_id}.pdf",
                        mime="application/pdf",
                        key=f"download_{journey_id}"
                    )

                except Exception:

                    st.error("PDF generation failed.")

        with st.expander("Version History"):

            versions = get_journey_versions(
                journey_id
            )

            if not versions:

                st.caption(
                    "No previous versions available."
                )

            for version in versions:

                st.write(
                    f"Version saved: {version['created_at']} UTC"
                )

                try:

                    old_itinerary = (
                        Itinerary.model_validate_json(
                            version["itinerary_json"]
                        )
                    )

                    st.caption(
                        f"Previous estimated cost: "
                        f"₹{old_itinerary.total_estimated_cost:,}"
                    )

                    historical_journey = {
                        **journey,
                        "itinerary_json": version["itinerary_json"],
                        "budget": version["budget"],
                        "travelers": version["travelers"]
                    }

                    st.button(
                        "Load This Version",
                        key=f"version_{version['id']}",
                        on_click=load_saved_journey,
                        args=(historical_journey,)
                    )

                except Exception:

                    st.warning(
                        "This version could not be loaded."
                    )

                st.divider()

        with st.expander("Delete Journey"):

            st.warning(
                "Deleting this journey also removes "
                "its saved version history."
            )

            confirmed = st.checkbox(
                "Confirm permanent deletion",
                key=f"confirm_delete_{journey_id}"
            )

            if st.button(
                "Delete Permanently",
                key=f"delete_{journey_id}",
                disabled=not confirmed
            ):

                delete_journey(journey_id)

                if st.session_state.get(
                    "active_journey_id"
                ) == journey_id:

                    st.session_state.pop(
                        "active_journey_id",
                        None
                    )

                st.rerun()
