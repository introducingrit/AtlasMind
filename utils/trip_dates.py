"""Shared trip-date handling for the dashboard, planner and discovery."""
from datetime import date, timedelta

import streamlit as st

MAX_TRIP_DAYS = 14
TRANSPORT_MODES = ["AI Recommended", "Flight", "Train", "Bus", "Car", "Mixed transport"]


def trip_duration(start, end, max_days=MAX_TRIP_DAYS):
    if start is None or end is None:
        raise ValueError("Select both the departure and return dates.")
    days = (end - start).days + 1
    if days < 1:
        raise ValueError("Return date cannot be before departure date.")
    if days > max_days:
        raise ValueError(f"Choose a trip of up to {max_days} days.")
    return days


def draft_dates(default_days=3):
    start = st.session_state.get("draft_start_date") or date.today()
    end = st.session_state.get("draft_end_date") or start + timedelta(days=default_days - 1)
    return start, end


def remember_dates(start, end):
    st.session_state["draft_start_date"] = start
    st.session_state["draft_end_date"] = end


def date_fields(prefix, default_days=3, *, stacked=False):
    start, end = draft_dates(default_days)
    a, b = (st, st) if stacked else st.columns(2)
    start = a.date_input("Departure date", value=start, key=f"{prefix}_start", format="DD/MM/YYYY")
    end = b.date_input("Return date", value=end, key=f"{prefix}_end", format="DD/MM/YYYY")
    return start, end


def date_range_label(start, end):
    return f"{start:%d %b %Y} – {end:%d %b %Y}" if start and end else "Dates not set"


def day_label(itinerary, day):
    if itinerary.start_date:
        return f"Day {day} · {itinerary.start_date + timedelta(days=day - 1):%d %b %Y}"
    return f"Day {day}"
