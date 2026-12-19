
import streamlit as st

from services.itinerary_editor import (
    modify_itinerary,
    calculate_itinerary_total
)

from utils.itinerary_comparator import (
    compare_itineraries
)


def invalidate_dependent_data():

    keys = [
        "geo_locations",
        "budget_advice",
        "budget_advice_context",
        "copilot_messages",
        "copilot_pending_prompt"
    ]

    for key in keys:

        st.session_state.pop(key, None)

    # Remove outdated imported budget values.
    for key in list(st.session_state.keys()):

        if key.startswith("bp_"):
            st.session_state.pop(key, None)


def apply_revision():

    revised = st.session_state.get(
        "pending_itinerary"
    )

    original = st.session_state.get(
        "itinerary"
    )

    if revised is None or original is None:
        return

    source = st.session_state.get(
        "revision_source"
    )

    if source != original.model_dump(mode="json"):

        reject_revision()

        st.session_state["editor_notice"] = (
            "The active itinerary changed. "
            "Generate a new revision."
        )

        return

    st.session_state["previous_itinerary"] = (
        original.model_copy(deep=True)
    )

    st.session_state["itinerary"] = revised

    invalidate_dependent_data()

    reject_revision()

    st.session_state["editor_notice"] = (
        "Your itinerary has been updated successfully."
    )


def reject_revision():

    for key in [
        "pending_itinerary",
        "revision_comparison",
        "revision_source"
    ]:

        st.session_state.pop(key, None)


def undo_revision():

    previous = st.session_state.get(
        "previous_itinerary"
    )

    if previous is not None:

        st.session_state["itinerary"] = previous

        st.session_state.pop(
            "previous_itinerary", None
        )

        reject_revision()

        invalidate_dependent_data()

        st.session_state["editor_notice"] = (
            "Your previous itinerary has been restored."
        )


def render_itinerary_editor():

    st.title("✨ Intelligent Itinerary Editor")

    st.caption(
        "Transform your travel plans using "
        "natural language instructions."
    )

    notice = st.session_state.pop(
        "editor_notice", None
    )

    if notice:
        st.info(notice)

    itinerary = st.session_state.get(
        "itinerary"
    )

    if itinerary is None:

        st.info(
            "Generate an AI itinerary before "
            "using the intelligent editor."
        )

        return

    budget = st.session_state.get(
        "trip_budget",
        st.session_state.get("budget", 30000)
    )

    with st.container(border=True):

        st.subheader("🌍 Active Itinerary")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Destination",
            itinerary.destination
        )

        col2.metric(
            "Duration",
            f"{itinerary.duration} days"
        )

        col3.metric(
            "Estimated Cost",
            f"₹{calculate_itinerary_total(itinerary):,}"
        )

    if "previous_itinerary" in st.session_state:

        st.button(
            "↩️ Undo Last Modification",
            on_click=undo_revision,
            use_container_width=True
        )

    st.subheader("💡 How should we improve your trip?")

    examples = [
        "Make the itinerary more relaxing.",
        "Reduce unnecessary expenses.",
        "Add more local food experiences.",
        "Include more nature activities.",
        "Replace expensive activities.",
        "Create a family-friendly itinerary."
    ]

    example = st.selectbox(
        "Suggested modifications",
        ["Custom request"] + examples
    )

    instruction = st.text_area(
        "Describe your desired changes",
        value=(
            ""
            if example == "Custom request"
            else example
        ),
        placeholder=(
            "Make Day 2 more adventurous "
            "while staying within my budget..."
        ),
        height=120,
        max_chars=2000
    )

    if st.button(
        "🔮 Generate Revised Itinerary",
        use_container_width=True
    ):

        if not instruction.strip():

            st.warning(
                "Please enter a modification request."
            )

        else:

            reject_revision()

            with st.spinner(
                "AtlasMind is redesigning your journey..."
            ):

                try:

                    revised = modify_itinerary(
                        itinerary,
                        instruction,
                        budget
                    )

                    comparison = compare_itineraries(
                        itinerary,
                        revised
                    )

                    st.session_state[
                        "pending_itinerary"
                    ] = revised

                    st.session_state[
                        "revision_comparison"
                    ] = comparison

                    st.session_state[
                        "revision_source"
                    ] = itinerary.model_dump(
                        mode="json"
                    )

                    st.success(
                        "Your proposed revision is ready."
                    )

                except Exception as error:

                    st.error(
                        "Unable to modify the itinerary."
                    )

                    st.caption(
                        type(error).__name__
                    )

    if "pending_itinerary" in st.session_state:

        render_revision_preview(budget)


def render_revision_preview(budget):

    revised = st.session_state[
        "pending_itinerary"
    ]

    comparison = st.session_state[
        "revision_comparison"
    ]

    st.divider()

    st.header("🔍 Review Proposed Changes")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Original Cost",
        f"₹{comparison['original_total']:,}"
    )

    col2.metric(
        "Revised Cost",
        f"₹{comparison['revised_total']:,}"
    )

    col3.metric(
        "Estimated Savings",
        f"₹{comparison['total_savings']:,}"
    )

    col4.metric(
        "Days Modified",
        comparison["days_modified"]
    )

    if comparison["revised_total"] > budget:

        st.warning(
            "The revised itinerary exceeds your budget."
        )

    else:

        st.success(
            "The revised estimate is within your budget."
        )

    for change in comparison["daily_changes"]:

        if not change["changed"]:
            continue

        with st.expander(
            f"📅 Day {change['day']} — Changes",
            expanded=True
        ):

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Removed activities**")

                if not change["removed"]:
                    st.caption("No activities removed.")

                for activity in change["removed"]:

                    st.error(activity)

            with col2:

                st.markdown("**Added activities**")

                if not change["added"]:
                    st.caption("No new activity names.")

                for activity in change["added"]:

                    st.success(activity)

            st.write(
                f"Original daily cost: "
                f"₹{change['original_cost']:,}"
            )

            st.write(
                f"Revised daily cost: "
                f"₹{change['revised_cost']:,}"
            )

    st.subheader("📋 Complete Revised Itinerary")

    for day in revised.days:

        with st.expander(f"Day {day.day}"):

            for activity in day.activities:

                st.markdown(
                    f"**{activity.time} — "
                    f"{activity.name}**"
                )

                st.write(activity.location)

                st.caption(
                    f"Estimated cost: "
                    f"₹{activity.estimated_cost:,}"
                )

                st.divider()

    st.caption(
        "Review all changes before approval. "
        "Costs remain AI-generated estimates. "
        "Applying changes will reset outdated "
        "budget, map and Copilot session data."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "❌ Reject Changes",
            on_click=reject_revision,
            use_container_width=True
        )

    with col2:

        st.button(
            "✅ Apply Changes",
            on_click=apply_revision,
            use_container_width=True,
            type="primary"
        )
