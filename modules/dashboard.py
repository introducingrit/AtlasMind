
import streamlit as st

from html import escape

from services.image_service import (
    get_destination_image
)


def navigate_to(page):

    st.session_state["navigation"] = page


def start_planning(destination, days, budget):

    if not destination.strip():

        st.session_state["dashboard_error"] = (
            "Please enter a destination."
        )

        return

    st.session_state.pop("dashboard_error", None)

    st.session_state["destination"] = destination.strip()
    st.session_state["days"] = days
    st.session_state["budget"] = budget

    navigate_to("🧭 AI Trip Planner")


def select_destination(destination):

    st.session_state["destination"] = destination

    navigate_to("🧭 AI Trip Planner")


def render_image_credit(image):

    if not image:
        return

    if image["source"] == "Unsplash":

        st.caption(
            f"Photo by "
            f"[{image['photographer']}]"
            f"({image['photographer_url']}) "
            f"on [Unsplash]({image['source_url']})"
        )



def render_hero():

    image = get_destination_image(
        "Himalayan mountains twilight"
    )

    background = (
        "linear-gradient(90deg, "
        "rgba(8,11,24,0.96), "
        "rgba(8,11,24,0.30))"
    )

    if image:
        image_url = escape(image["url"], quote=True)
        background += f", url('{image_url}')"
    else:
        background += (
            ", linear-gradient(125deg, "
            "#312e81, #11162b)"
        )

    st.html(f"""
<div class="atlas-hero" style="background-image:{background};">
    <div class="atlas-eyebrow">
        ✦ THE FUTURE OF TRAVEL PLANNING
    </div>
    <h1>
        Explore smarter.<br>
        <span>Travel further.</span>
    </h1>
    <p>
        Discover extraordinary destinations,
        create personalized itineraries and
        experience intelligent travel planning.
    </p>
    <div class="atlas-hero-tags">
        <span>✦ AI Powered</span>
        <span>🌍 Global Discovery</span>
        <span>⚡ Smart Planning</span>
    </div>
</div>
""")

    render_image_credit(image)

    st.button(
        "🚀 Start Your Adventure",
        on_click=navigate_to,
        args=("🧭 AI Trip Planner",),
        use_container_width=True,
        type="primary"
    )



def render_features():

    st.subheader("✦ Your Travel Intelligence Hub")

    features = [
        (
            "🧠",
            "AI Trip Planner",
            "Personalized day-by-day travel itineraries.",
            "🧭 AI Trip Planner"
        ),
        (
            "🌍",
            "Destination Explorer",
            "Discover destinations matching your interests.",
            "🌍 Explore Destinations"
        ),
        (
            "💰",
            "Budget Intelligence",
            "Analyze and optimize your travel expenses.",
            "💰 Budget Planner"
        ),
        (
            "🛰️",
            "Travel Intelligence",
            "Interactive maps and weather forecasts.",
            "🛰️ Travel Intelligence"
        ),
        (
            "🤖",
            "AI Copilot",
            "Your context-aware travel companion.",
            "💬 AI Travel Assistant"
        ),
        (
            "✨",
            "Itinerary Editor",
            "Redesign your journey with natural language.",
            "✨ Itinerary Editor"
        ),
        (
            "🗂️",
            "My Journeys",
            "Save, manage and export your adventures.",
            "🗂️ My Journeys"
        )
    ]

    for start in range(0, len(features), 3):

        columns = st.columns(3)

        for column, feature in zip(
            columns,
            features[start:start + 3]
        ):

            icon, title, description, page = feature

            with column:

                st.markdown(
                    f"""
                    <div class="atlas-feature">
                        <div class="atlas-feature-icon">
                            {icon}
                        </div>
                        <h3>{title}</h3>
                        <p>{description}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.button(
                    f"Explore {title} →",
                    key=f"feature_{title}",
                    on_click=navigate_to,
                    args=(page,),
                    use_container_width=True
                )



def render_destinations():

    st.subheader("🌍 Discover Your Next Adventure")

    st.caption(
        "Explore the world through curated travel inspiration."
    )

    destinations = [
        ("Kyoto", "Japan", "Culture & Heritage"),
        ("Reykjavik", "Iceland", "Nature & Adventure"),
        ("Bali", "Indonesia", "Relaxation & Nature")
    ]

    columns = st.columns(3)

    for column, destination in zip(
        columns,
        destinations
    ):

        name, country, category = destination
        location = f"{name}, {country}"

        with column:

            image = get_destination_image(location)

            background = (
                "linear-gradient(0deg, "
                "rgba(8,11,24,0.98), "
                "transparent)"
            )

            if image:
                image_url = escape(
                    image["url"],
                    quote=True
                )
                background += f", url('{image_url}')"

            else:
                background += (
                    ", linear-gradient(145deg, "
                    "#312e81, #11162b)"
                )

            st.html(f"""
<div class="atlas-destination"
     style="background-image:{background};">
    <div class="atlas-destination-content">
        <span class="atlas-destination-tag">
            {escape(category)}
        </span>
        <h2>{escape(name)}</h2>
        <p>{escape(country)}</p>
    </div>
</div>
""")

            render_image_credit(image)

            st.button(
                f"Explore {name} →",
                key=f"discover_{name}",
                on_click=select_destination,
                args=(location,),
                use_container_width=True
            )



def render_quick_planner():

    st.subheader("🚀 Where To Next?")

    st.caption(
        "Your next extraordinary journey starts here."
    )

    with st.container(border=True):

        destination = st.text_input(
            "🌍 Dream destination",
            placeholder="e.g. Paris, France",
            key="dashboard_destination"
        )

        col1, col2 = st.columns(2)

        with col1:

            days = st.number_input(
                "📅 Trip duration",
                min_value=1,
                max_value=14,
                value=3,
                key="dashboard_days"
            )

        with col2:

            budget = st.number_input(
                "💰 Total budget (INR)",
                min_value=1000,
                value=30000,
                step=1000,
                key="dashboard_budget"
            )

        st.button(
            "✨ Start Planning My Journey",
            on_click=start_planning,
            args=(destination, days, budget),
            use_container_width=True,
            type="primary"
        )

        if st.session_state.get("dashboard_error"):

            st.warning(
                st.session_state["dashboard_error"]
            )


def render_dashboard():

    render_hero()

    st.divider()

    render_quick_planner()

    st.divider()

    render_destinations()

    st.divider()

    render_features()

    st.divider()

    st.markdown(
        """
        <div class="atlas-footer">
            <h3>🌌 AtlasMind</h3>
            <p>Explore smarter. Travel further.</p>
            <p>Powered by Python, Streamlit & Groq AI</p>
        </div>
        """,
        unsafe_allow_html=True
    )
