
import streamlit as st


def render_budget_health(total, budget, travelers, days):

    remaining = budget - total

    utilization = (
        total / budget * 100
        if budget > 0 else 0
    )

    if utilization > 100:
        status = "Over Budget"
        color = "#FB7185"

    elif utilization >= 90:
        status = "Tight Budget"
        color = "#FBBF24"

    else:
        status = "Healthy Budget"
        color = "#34D399"

    st.html(f"""
<div class="budget-health">

    <div class="atlas-eyebrow">
        ✦ BUDGET INTELLIGENCE
    </div>

    <h2 style="color:{color};">{status}</h2>

    <div class="budget-health-number">
        {utilization:.1f}%
    </div>

    <p>Estimated budget utilization</p>

    <div class="discovery-progress">
        <div class="discovery-progress-fill"
             style="width:{min(utilization, 100)}%;
                    background:{color};">
        </div>
    </div>

</div>
""")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Remaining budget",
        f"₹{remaining:,}"
    )

    col2.metric(
        "Cost per traveler",
        f"₹{total / max(travelers, 1):,.0f}"
    )

    col3.metric(
        "Average daily cost",
        f"₹{total / max(days, 1):,.0f}"
    )

    st.caption(
        "Based on estimated itinerary expenses. "
        "Excluded expenses may increase actual costs."
    )
