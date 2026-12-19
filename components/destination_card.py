from components.luxe import photo_background, photo_credit

from html import escape

import streamlit as st

from services.image_service import get_destination_image


def get_match_color(score):

    if score >= 90:
        return "#83B29A"

    if score >= 75:
        return "#D4B483"

    if score >= 60:
        return "#B8A18A"

    return "#DBA46F"


def render_destination_card(
    destination,
    preferences,
    on_select,
    card_id
):

    location = (
        f"{destination.name}, "
        f"{destination.country}"
    )

    image = get_destination_image(location)

    score = max(
        0,
        min(100, destination.match_score)
    )

    match_color = get_match_color(score)

    background = photo_background(image)

    with st.container(border=True):

        st.html(f"""
<div class="discovery-photo"
     style="background-image:{background};">

    <div class="discovery-type">
        {escape(destination.travel_category)}
    </div>

    <div class="discovery-photo-content">

        <h2>{escape(destination.name)}</h2>

        <p>{escape(destination.country)}</p>

    </div>

</div>
""")

        photo_credit(image)

        st.html(f"""
<div class="discovery-match">

    <div class="discovery-match-header">

        <span>✦ AI Compatibility</span>

        <strong style="color:{match_color};">
            {score}%
        </strong>

    </div>

    <div class="discovery-progress">

        <div class="discovery-progress-fill"
             style="width:{score}%;
                    background:{match_color};">
        </div>

    </div>

</div>
""")

        st.write(destination.description)

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Estimated minimum",
                f"₹{destination.estimated_min_cost:,}"
            )

        with col2:

            st.metric(
                "Estimated maximum",
                f"₹{destination.estimated_max_cost:,}"
            )

        if destination.estimated_max_cost <= preferences["budget"]:
            st.success("Estimated within budget")
        elif destination.estimated_min_cost <= preferences["budget"]:
            st.warning("May exceed budget")
        else:
            st.warning("Estimated above budget")

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**📅 Recommended duration**")

            st.write(
                f"{destination.recommended_days} days"
            )

        with col2:

            st.markdown("**🌤️ Best time to visit**")

            st.write(
                destination.best_time_to_visit
            )

        st.markdown("**✨ Destination highlights**")

        highlights = "".join(
            f'<span class="discovery-tag">'
            f'{escape(highlight)}</span>'
            for highlight in destination.highlights
        )

        st.html(
            f'<div class="discovery-tags">'
            f'{highlights}</div>'
        )

        with st.expander(
            "Why AtlasMind recommends this"
        ):

            for reason in destination.reasons_to_visit:

                st.write(f"{reason}")

        st.button(
            f"Plan Trip to {destination.name}",
            key=f"plan_destination_{card_id}",
            on_click=on_select,
            args=(destination, preferences),
            use_container_width=True,
            type="primary"
        )
