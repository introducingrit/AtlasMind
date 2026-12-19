"""Dashboard trip-date selection and active itinerary schedule."""
from calendar import Calendar
from datetime import date, timedelta
from html import escape
import streamlit as st
from utils.trip_dates import date_fields, remember_dates, trip_duration, day_label, date_range_label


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
    st.caption("Choose dates for your next journey.")
    start, end = date_fields("dashboard_dates", stacked=True)
    try:
        duration = trip_duration(start, end)
    except ValueError as exc:
        st.warning(str(exc))
        duration = 0
    else:
        remember_dates(start, end)
        st.caption(f"{date_range_label(start, end)} · {duration} day(s)")
    dates = scheduled_days(start, duration)
    months = list(dict.fromkeys(day.replace(day=1) for day in dates))
    if not months:
        months = [date.today().replace(day=1)]
    for month in months:
        st.html(calendar_markup(month, dates))
    if itinerary is None:
        return
    st.divider()
    st.subheader("Active itinerary")
    if itinerary.start_date:
        st.caption(date_range_label(itinerary.start_date, itinerary.end_date))
    else:
        st.caption("This saved itinerary has no travel dates.")
    selected = st.selectbox("View schedule", range(itinerary.duration),
                            format_func=lambda i: day_label(itinerary, i + 1),
                            key="luxe_calendar_day")
    plan = itinerary.days[selected]
    st.html(f'<div class="schedule-title">{escape(plan.title)}</div>')
    st.html(''.join(
        f'<div class="schedule-item"><time>{escape(a.time)}</time>'
        f'<span>{escape(a.name)}</span></div>' for a in plan.activities
    ))
