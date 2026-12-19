
from html import escape

import streamlit as st

from services.image_service import get_destination_image


CATEGORY_ICONS = {
    "food": "🍜",
    "transport": "🚆",
    "sightseeing": "🏛️",
    "shopping": "🛍️",
    "other": "✨"
}


def render_photo_credit(image):

    if image and image["source"] == "Unsplash":

        st.caption(
            f"Photo by "
            f"[{image['photographer']}]"
            f"({image['photographer_url']}) "
            f"on [Unsplash]({image['source_url']})"
        )


def render_itinerary_hero(itinerary):

    image = get_destination_image(
        itinerary.destination
    )

    background = (
        "linear-gradient(90deg,"
        "rgba(8,11,24,0.95),"
        "rgba(8,11,24,0.25)),"
        "linear-gradient(135deg,#312e81,#11162b)"
    )

    if image:

        url = escape(image["url"], quote=True)

        background = (
            "linear-gradient(90deg,"
            "rgba(8,11,24,0.95),"
            "rgba(8,11,24,0.25)),"
            f"url('{url}')"
        )

    st.html(f"""
<div class="journey-hero"
     style="background-image:{background};">

    <div class="atlas-eyebrow">
        ✦ YOUR PERSONALIZED JOURNEY
    </div>

    <h1>{escape(itinerary.destination)}</h1>

    <p>{itinerary.duration} days of exploration</p>

</div>
""")

    render_photo_credit(image)


def render_activity(activity, destination, show_photos):

    icon = CATEGORY_ICONS.get(
        activity.category,
        "✨"
    )

    image = None

    if (
        show_photos
        and activity.category == "sightseeing"
    ):

        image = get_destination_image(
            f"{activity.location}, {destination}"
        )

    with st.container(border=True):

        st.html(f"""
<div class="timeline-activity">

    <div class="timeline-time">
        {icon} {escape(activity.time)}
    </div>

    <h3>{escape(activity.name)}</h3>

    <div class="timeline-location">
        📍 {escape(activity.location)}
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

        if image:

            st.image(
                image["url"],
                use_container_width=True
            )

            render_photo_credit(image)


def render_timeline(itinerary):

    st.subheader("🗺️ Your Journey Timeline")

    selected_day = st.selectbox(
        "Explore your itinerary",
        options=list(range(1, itinerary.duration + 1)),
        format_func=lambda day: f"Day {day}",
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
        DAY {day.day:02d}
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
