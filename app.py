from modules.destination_explorer import render_destination_explorer
import streamlit as st
from config.config import PUBLIC_DEMO
from modules.dashboard import render_dashboard
from styles.theme_loader import load_theme
from modules.my_journeys import render_my_journeys
from database.db_manager import initialize_database
from modules.itinerary_editor import render_itinerary_editor
from modules.ai_assistant import render_ai_assistant
from modules.travel_intelligence import render_travel_intelligence
from modules.trip_planner import render_trip_planner
from modules.budget_planner import render_budget_planner
# Page configuration
st.set_page_config(
    page_title="AtlasMind | AI Travel Planner",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded"
)
load_theme()
initialize_database()
# Custom futuristic styling


# Sidebar
with st.sidebar:
    st.markdown("## 🌌 AtlasMind")
    st.caption("Explore smarter. Travel further.")
    st.divider()

    st.markdown("### Navigation")
    page = st.radio(
        "Choose a section",
        [
            "🏠 Dashboard",
            "🧭 AI Trip Planner",
            "🌍 Explore Destinations",
            "💰 Budget Planner",
            "🛰️ Travel Intelligence",
            "💬 AI Travel Assistant",
            "✨ Itinerary Editor",
            "🗂️ My Journeys"
        ],
        label_visibility="collapsed",
        key="navigation"
    )

    st.divider()
    st.caption("Powered by Groq AI")

# Hero section

if page == "🏠 Dashboard":
    render_dashboard()

elif page == "🧭 AI Trip Planner":
    render_trip_planner()

elif page == "🌍 Explore Destinations":
    render_destination_explorer()

elif page == "💰 Budget Planner":
    render_budget_planner()

elif page == "🛰️ Travel Intelligence":
    render_travel_intelligence()

elif page == "💬 AI Travel Assistant":
    render_ai_assistant()

elif page == "✨ Itinerary Editor":
    render_itinerary_editor()

elif page == "🗂️ My Journeys":

    if PUBLIC_DEMO:

        st.info(
            "Persistent journey storage is disabled "
            "in the public demonstration."
        )

    else:

        render_my_journeys()


st.markdown("""
<div class="hero">
    <h1>Explore Beyond Boundaries.</h1>
    <p>Your intelligent travel companion. Plan smarter journeys,
    discover hidden destinations and experience the world differently.</p>
</div>
""", unsafe_allow_html=True)

st.write("")
