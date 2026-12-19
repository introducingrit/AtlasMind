from components.luxe import photo_background, photo_credit, valid_photo_url
from utils.trip_dates import day_label, date_range_label

from html import escape

import streamlit as st

from services.image_service import get_destination_image



def render_itinerary_hero(itinerary):

    image = get_destination_image(
        itinerary.destination
    )

    background = photo_background(image, hero=True)

    st.html(f"""
<div class="journey-hero"
     style="background-image:{background};">

    <div class="atlas-eyebrow">
        Your personalised journey
    </div>

    <h1>{escape(itinerary.destination)}</h1>

    <p>{itinerary.duration} days of exploration{(" · " + escape(date_range_label(itinerary.start_date, itinerary.end_date))) if itinerary.start_date else ""}</p>

</div>
""")

    photo_credit(image)


def render_activity(activity, destination, show_photos):

    icon = activity.category.title()

    image = None

    if (
        show_photos
        and activity.category == "sightseeing"
    ):

        image = get_destination_image(
            f"{activity.name}, {activity.location}, {destination}"
        )

    with st.container(border=True):
        photo_url = valid_photo_url(image)
        if photo_url:
            details, photo = st.columns([4, 1.35], gap="medium")
        else:
            details = st.container()
        details.html(f"""
<div class="timeline-activity">

    <div class="timeline-time">
        {icon} {escape(activity.time)}
    </div>

    <h3>{escape(activity.name)}</h3>

    <div class="timeline-location">
        {escape(activity.location)}
    </div>

    <p>{escape(activity.description)}</p>

    <div class="timeline-bottom">

        <span>{escape(activity.category.title())}</span>

        <strong>
            ₹{activity.estimated_cost:,}
        </strong>

    </div>

</div>
""")

        if photo_url:
            with photo:
                st.image(photo_url, width=220)
                photo_credit(image)


def render_timeline(itinerary):

    st.subheader("Your Journey Timeline")

    selected_day = st.selectbox(
        "Explore your itinerary",
        options=list(range(1, itinerary.duration + 1)),
        format_func=lambda day: day_label(itinerary, day),
        key="timeline_selected_day"
    )

    show_photos = st.checkbox(
        "Show sightseeing photographs",
        value=False,
        key="timeline_show_photos"
    )

    st.caption(
        "Photographs are illustrative search results "
        "and may not depict the exact attraction."
    )

    for day in itinerary.days:

        if day.day != selected_day:
            continue

        st.html(f"""
<div class="timeline-day">

    <div class="atlas-eyebrow">
        {escape(day_label(itinerary, day.day).upper())}
    </div>

    <h2>{escape(day.title)}</h2>

    <p>
        {len(day.activities)} activities ·
        Estimated ₹{day.total_cost:,}
    </p>

</div>
""")

        for activity in day.activities:

            render_activity(
                activity,
                itinerary.destination,
                show_photos
            )
