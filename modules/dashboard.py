"""Obsidian Luxe dashboard. All photography is retrieved dynamically."""
import streamlit as st
from html import escape
from services.image_service import get_destination_image
from components.luxe import photo_background, photo_credit
from components.journey_calendar import render_journey_calendar
from utils.trip_dates import draft_dates, remember_dates, trip_duration, date_range_label


def navigate_to(page):
    st.session_state["navigation"] = page


def start_planning():
    destination = st.session_state.get("dashboard_destination", "").strip()
    origin = st.session_state.get("dashboard_origin", "").strip()
    if not destination:
        st.session_state["dashboard_error"] = "Please enter a destination."
        return
    if not origin:
        st.session_state["dashboard_error"] = "Please enter your departure city."
        return
    start, end = draft_dates()
    start = st.session_state.get("dashboard_dates_start", start)
    end = st.session_state.get("dashboard_dates_end", end)
    try:
        days = trip_duration(start, end)
    except ValueError as exc:
        st.session_state["dashboard_error"] = str(exc)
        return
    remember_dates(start, end)
    st.session_state.pop("dashboard_error", None)
    st.session_state.update({
        "destination": destination,
        "origin": origin,
        "days": days,
        "budget": st.session_state["dashboard_budget"],
    })
    navigate_to("🧭 AI Trip Planner")


def select_destination(destination):
    st.session_state["destination"] = destination
    navigate_to("🧭 AI Trip Planner")


def render_hero():
    image = get_destination_image("Lake Como Italy lake villas mountains")
    st.html(f'''
    <section class="atlas-hero" style="background-image:{photo_background(image, hero=True)}">
        <div class="atlas-eyebrow">Discover the extraordinary</div>
        <h1>The world<br>awaits <em>you.</em></h1>
        <p>Personalised journeys, thoughtful discoveries and every detail considered.</p>
    </section>''')
    photo_credit(image)


def render_quick_planner():
    with st.container(border=True):
        st.subheader("Design your escape")
        a, b = st.columns(2)
        a.text_input("Departure city / airport", value=st.session_state.get("origin", ""),
                     placeholder="e.g. Kolkata, India", key="dashboard_origin")
        b.text_input("Destination", value=st.session_state.get("destination", ""),
                     placeholder="Where would you like to go?", key="dashboard_destination")
        st.number_input("Budget (INR)", min_value=1000,
                        value=max(1000, st.session_state.get("budget", 30000)), step=1000,
                        key="dashboard_budget")
        st.caption("Select your departure and return dates in the Your schedule calendar.")
        st.button("Plan my journey →", on_click=start_planning, type="primary",
                  use_container_width=True)
        if st.session_state.get("dashboard_error"):
            st.warning(st.session_state["dashboard_error"])


def render_destinations():
    st.subheader("Curated escapes")
    st.caption("A little inspiration for your next journey.")
    for col, (name, country, category) in zip(st.columns(3), [
        ("Kyoto", "Japan", "Heritage"),
        ("Zermatt", "Switzerland", "Alpine retreat"),
        ("Amalfi", "Italy", "Coastal escape"),
    ]):
        with col:
            location = f"{name}, {country}"
            image = get_destination_image(location)
            st.html(f'''
            <div class="atlas-destination" style="background-image:{photo_background(image)}">
              <div class="atlas-destination-content">
                <span>{escape(category)}</span><h2>{escape(name)}</h2>
                <p>{escape(country)}</p>
              </div>
            </div>''')
            photo_credit(image)
            st.button(f"Explore {name}", key=f"discover_{name}", on_click=select_destination,
                      args=(location,), use_container_width=True)


def render_features():
    st.subheader("Your travel studio")
    features = [
        ("Discover", "Find destinations that fit your interests.", "🌍 Explore Destinations"),
        ("Budget Studio", "Make every rupee count.", "💰 Budget Planner"),
        ("Maps & Weather", "Explore places and forecast conditions.", "🛰️ Travel Intelligence"),
        ("AI Concierge", "Ask, refine and personalise your journey.", "💬 AI Travel Assistant"),
        ("Itinerary Editor", "Reimagine the details of your trip.", "✨ Itinerary Editor"),
        ("My Journeys", "Manage your saved travel collection.", "🗂️ My Journeys"),
    ]
    for start in range(0, len(features), 3):
        for col, (title, description, page) in zip(st.columns(3), features[start:start+3]):
            with col:
                with st.container(border=True):
                    st.html(f'<div class="atlas-feature"><h3>{escape(title)}</h3><p>{escape(description)}</p></div>')
                    st.button("Open →", key=f"feature_{title}", on_click=navigate_to,
                              args=(page,), use_container_width=True)


def render_active_trip(itinerary):
    with st.container(border=True):
        st.subheader("Active journey")
        if itinerary:
            st.html(f'<div class="active-trip"><h3>{escape(itinerary.destination)}</h3>'
                    f'<p>{itinerary.duration} days · {st.session_state.get("trip_travelers", 1)} traveler(s)</p></div>')
            if itinerary.origin:
                st.caption(f"From {itinerary.origin}")
            if itinerary.start_date:
                st.caption(date_range_label(itinerary.start_date, itinerary.end_date))
            total = itinerary.total_estimated_cost
            budget = st.session_state.get("trip_budget", 30000)
            st.metric("Estimated expenses", f"₹{total:,}")
            st.progress(min(total / max(budget, 1), 1.0))
            st.caption(f"Budget ₹{budget:,} · estimates only")
            st.button("View itinerary →", key="active_journey_link", on_click=navigate_to,
                      args=("🧭 AI Trip Planner",), use_container_width=True)
        else:
            st.caption("Your current itinerary and estimated spending will appear here.")
            st.button("Create a journey →", key="empty_journey_link", on_click=navigate_to,
                      args=("🧭 AI Trip Planner",), use_container_width=True)


def render_dashboard():
    st.html('<header class="luxe-page dashboard-heading"><h1>Where to next?</h1>'
            '<p>Plan your next adventure with AtlasMind.</p></header>')
    itinerary = st.session_state.get("itinerary")
    main, rail = st.columns([2.35, 1], gap="large")
    with main:
        render_hero()
        render_quick_planner()
        render_destinations()
    with rail:
        render_active_trip(itinerary)
        with st.container(border=True):
            render_journey_calendar(itinerary)
        with st.container(border=True):
            st.html('<div class="concierge-card"><span class="luxe-mark">✧</span><h3>AI Concierge</h3>'
                    '<p>Get considered suggestions for every stage of your trip.</p></div>')
            st.button("Ask AtlasMind →", on_click=navigate_to, args=("💬 AI Travel Assistant",),
                      key="dashboard_concierge", use_container_width=True)
    st.divider()
    render_features()
    st.html('<div class="atlas-footer">AtlasMind <span>·</span> Explore smarter. Travel further.</div>')
