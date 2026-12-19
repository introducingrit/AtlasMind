"""An optional session-only calendar for the active itinerary."""
from calendar import Calendar
from datetime import date, timedelta
from html import escape
import streamlit as st


def scheduled_days(start, duration):
    if start is None or duration <= 0:
        return []
    return [start + timedelta(days=i) for i in range(duration)]


def calendar_markup(month, travel_days):
    cells = []
    for day in Calendar(firstweekday=0).itermonthdates(month.year, month.month):
        classes = ["calendar-day"]
        if day.month != month.month:
            classes.append("outside")
        if day in travel_days:
            classes.append("travel")
        if day == date.today():
            classes.append("today")
        cells.append(f'<span class="{" ".join(classes)}">{day.day}</span>')
    return (
        '<div class="calendar-month">' + month.strftime("%B %Y") + '</div>'
        '<div class="calendar-grid">'
        + ''.join(f'<span class="calendar-week">{d}</span>' for d in ["M","T","W","T","F","S","S"])
        + ''.join(cells) + '</div>'
    )


def render_journey_calendar(itinerary):
    st.subheader("Your schedule")
    if itinerary is None:
        st.html(calendar_markup(date.today(), []))
        st.caption("Create a trip to add dates to your schedule.")
        return
    # Use a non-widget key to preserve the chosen date across pages.
    start = st.session_state.get("luxe_trip_start")
    if "luxe_start_input" not in st.session_state:
        st.session_state["luxe_start_input"] = start
    start = st.date_input("Trip start date", key="luxe_start_input", value=None)
    st.session_state["luxe_trip_start"] = start
    dates = scheduled_days(start, itinerary.duration)
    st.html(calendar_markup(start or date.today(), dates))
    if start:
        st.caption(f"{dates[0]:%d %b %Y} – {dates[-1]:%d %b %Y} · session only")
        day_labels = [f"Day {i + 1} · {day:%d %b}" for i, day in enumerate(dates)]
    else:
        st.caption("Choose a start date to see your itinerary on the calendar.")
        day_labels = [f"Day {i+1}" for i in range(itinerary.duration)]
    selected = st.selectbox("View schedule", range(itinerary.duration),
                            format_func=lambda i: day_labels[i], key="luxe_calendar_day")
    plan = itinerary.days[selected]
    st.html(f'<div class="schedule-title">{escape(plan.title)}</div>')
    st.html(''.join(
        f'<div class="schedule-item"><time>{escape(a.time)}</time>'
        f'<span>{escape(a.name)}</span></div>' for a in plan.activities
    ))
