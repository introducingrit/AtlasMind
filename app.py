import streamlit as st

from config.config import PUBLIC_DEMO
from database.db_manager import initialize_database
from modules.dashboard import render_dashboard
from modules.trip_planner import render_trip_planner
from modules.destination_explorer import render_destination_explorer
from modules.budget_planner import render_budget_planner
from modules.travel_intelligence import render_travel_intelligence
from modules.ai_assistant import render_ai_assistant
from modules.itinerary_editor import render_itinerary_editor
from modules.my_journeys import render_my_journeys
from styles.theme_loader import load_theme

st.set_page_config(
    page_title="AtlasMind | The Art of Exploration",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)
load_theme()
if not PUBLIC_DEMO:
    initialize_database()

# Keep the original route identifiers so existing callbacks still work.
ROUTES = {
    "🏠 Dashboard": ("Overview", render_dashboard),
    "🧭 AI Trip Planner": ("Trip Planner", render_trip_planner),
    "🌍 Explore Destinations": ("Discover", render_destination_explorer),
    "💰 Budget Planner": ("Budget Studio", render_budget_planner),
    "🛰️ Travel Intelligence": ("Maps & Weather", render_travel_intelligence),
    "💬 AI Travel Assistant": ("AI Concierge", render_ai_assistant),
    "✨ Itinerary Editor": ("Itinerary Editor", render_itinerary_editor),
    "🗂️ My Journeys": ("My Journeys", render_my_journeys),
}

with st.sidebar:
    st.html('''
    <div class="luxe-brand">
        <span class="luxe-mark" aria-hidden="true">✧</span>
        <div><strong>AtlasMind</strong><small>THE ART OF EXPLORATION</small></div>
    </div>
    ''')
    st.radio(
        "Workspace",
        list(ROUTES),
        format_func=lambda route: ROUTES[route][0],
        key="navigation",
    )
    st.html('''
    <div class="sidebar-note"><span class="status-dot"></span>
    <div>AI travel concierge<small>Powered by Groq</small></div></div>
    ''')
    if PUBLIC_DEMO:
        st.caption("Public demo · journeys are session-only")

page = st.session_state["navigation"]
if page == "🗂️ My Journeys" and PUBLIC_DEMO:
    st.title("My Journeys")
    st.info("Saved journey storage is disabled in this public demo. You can still generate journeys, edit them, and download PDF guides.")
else:
    ROUTES[page][1]()
