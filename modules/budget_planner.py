from components.luxe import style_chart
from components.luxe import page_heading

import streamlit as st
from datetime import date, timedelta
from utils.trip_dates import draft_dates, trip_duration
import pandas as pd
import plotly.express as px

from utils.budget_calculator import (
    extract_itinerary_expenses,
    calculate_budget,
    simulate_expenses
)

from services.groq_service import generate_ai_response


DEFAULT_EXPENSES = {
    "Accommodation": 8000,
    "Food": 5000,
    "Transport": 4000,
    "Round-trip fares": 0,
    "Sightseeing": 3000,
    "Shopping": 1000,
    "Other": 0,
    "Miscellaneous": 1000
}


def load_itinerary_budget():

    itinerary = st.session_state.get("itinerary")

    if itinerary is None:
        return

    expenses = extract_itinerary_expenses(itinerary)

    st.session_state["bp_budget"] = (
        st.session_state.get("trip_budget", 30000)
    )

    start = itinerary.start_date or date.today()
    end = itinerary.end_date or start + timedelta(days=itinerary.duration - 1)
    st.session_state["bp_start_date"] = start
    st.session_state["bp_end_date"] = end

    st.session_state["bp_travelers"] = (
        st.session_state.get("trip_travelers", 1)
    )

    for category, amount in expenses.items():

        st.session_state[f"bp_{category}"] = amount


def render_budget_planner():

    page_heading('Budget Studio', 'Understand your estimated expenses, compare scenarios and plan with confidence.')

    itinerary = st.session_state.get("itinerary")

    if itinerary is not None:

        st.info(
            f"Import expenses from your trip to "
            f"{itinerary.destination}."
        )

        st.button(
            "Import AI Itinerary Expenses",
            on_click=load_itinerary_budget,
            use_container_width=True
        )

    else:

        st.caption(
            "No generated itinerary found. "
            "You can create a manual budget below."
        )

    st.subheader("Budget Configuration")

    col1, col2 = st.columns(2)

    with col1:

        budget = st.number_input(
            "Total Budget (INR)",
            min_value=1000,
            value=30000,
            step=1000,
            key="bp_budget"
        )

    with col2:

        travelers = st.number_input(
            "Travelers",
            min_value=1,
            max_value=20,
            value=1,
            key="bp_travelers"
        )

    default_start, default_end = draft_dates(default_days=5)
    a, b = st.columns(2)
    start_date = a.date_input("Departure date", value=st.session_state.get("bp_start_date", default_start),
                               key="bp_start_date", format="DD/MM/YYYY")
    end_date = b.date_input("Return date", value=st.session_state.get("bp_end_date", default_end),
                             key="bp_end_date", format="DD/MM/YYYY")
    try:
        days = trip_duration(start_date, end_date, max_days=30)
    except ValueError as exc:
        st.warning(str(exc))
        return
    st.caption(f"Budget period: {days} day(s)")

    reserve = st.slider(
        "Emergency Reserve (%)",
        min_value=0,
        max_value=30,
        value=10,
        key="bp_reserve"
    )

    st.subheader("Expense Allocation")

    expenses = {}

    columns = st.columns(2)

    for index, (category, default) in enumerate(
        DEFAULT_EXPENSES.items()
    ):

        with columns[index % 2]:

            expenses[category] = st.number_input(
                category,
                min_value=0,
                value=default,
                step=100,
                key=f"bp_{category}"
            )

    analysis = calculate_budget(
        expenses,
        budget,
        days,
        travelers,
        reserve
    )

    st.divider()

    render_budget_overview(analysis, budget)

    analytics_tab, simulation_tab, ai_tab = st.tabs(
        [
            "Expense Analytics",
            "What-if Simulator",
            "AI Budget Advisor"
        ]
    )

    with analytics_tab:

        render_expense_charts(expenses)

    with simulation_tab:

        render_simulator(
            expenses,
            budget,
            days,
            travelers,
            reserve
        )

    with ai_tab:

        render_ai_advisor(
            expenses,
            analysis,
            budget,
            days,
            travelers
        )


def render_budget_overview(analysis, budget):

    st.subheader("Financial Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Estimated Expenses",
        f"₹{analysis['total_expenses']:,}"
    )

    col2.metric(
        "Emergency Reserve",
        f"₹{analysis['emergency_reserve']:,}"
    )

    col3.metric(
        "Available Balance",
        f"₹{analysis['remaining_budget']:,}"
    )

    col4.metric(
        "Budget Utilization",
        f"{analysis['utilization']}%"
    )

    st.progress(
        min(analysis["utilization"] / 100, 1.0)
    )

    status = analysis["status"]

    if status == "Over Budget":

        st.error(
            f"Budget exceeded by "
            f"₹{abs(analysis['remaining_budget']):,}"
        )

    elif status == "Tight Budget":

        st.warning(
            "Your budget has limited flexibility."
        )

    else:

        st.success(
            "Your estimated expenses and reserve "
            "are within budget."
        )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Cost Per Person",
        f"₹{analysis['cost_per_person']:,.2f}"
    )

    col2.metric(
        "Daily Trip Cost",
        f"₹{analysis['cost_per_day']:,.2f}"
    )

    col3.metric(
        "Daily Cost Per Person",
        f"₹{analysis['cost_per_person_per_day']:,.2f}"
    )


def render_expense_charts(expenses):

    df = pd.DataFrame({
        "Category": list(expenses.keys()),
        "Cost": list(expenses.values())
    })

    if df["Cost"].sum() == 0:

        st.info("Add expenses to view analytics.")
        return

    df["Share (%)"] = (
        df["Cost"] / df["Cost"].sum() * 100
    ).round(2)

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            df,
            names="Category",
            values="Cost",
            hole=0.6,
            title="Expense Distribution",
            color_discrete_sequence=[
                "#659B83",
                "#D4B483",
                "#B58C81",
                "#A77B50",
                "#9BAE9C",
                "#58736A",
                "#E1D5BD"
            ]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            df.sort_values("Cost"),
            x="Cost",
            y="Category",
            orientation="h",
            title="Category Comparison",
            color_discrete_sequence=["#659B83"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )


def render_simulator(
    expenses,
    budget,
    days,
    travelers,
    reserve
):

    st.subheader("Travel Expense Simulator")

    st.caption(
        "Adjust estimated costs without modifying "
        "your original budget."
    )

    adjustments = {}

    for category in expenses:

        adjustments[category] = st.slider(
            f"{category} adjustment (%)",
            min_value=-80,
            max_value=100,
            value=0,
            step=5,
            key=f"simulation_{category}"
        )

    simulated = simulate_expenses(
        expenses,
        adjustments
    )

    original_total = sum(expenses.values())
    simulated_total = sum(simulated.values())

    savings = original_total - simulated_total

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Original Expenses",
        f"₹{original_total:,}"
    )

    col2.metric(
        "Simulated Expenses",
        f"₹{simulated_total:,}"
    )

    col3.metric(
        "Potential Savings",
        f"₹{savings:,}"
    )

    analysis = calculate_budget(
        simulated,
        budget,
        days,
        travelers,
        reserve
    )

    render_budget_overview(analysis, budget)

    comparison = pd.DataFrame({
        "Category": list(expenses.keys()),
        "Original": list(expenses.values()),
        "Simulated": list(simulated.values())
    })

    fig = px.bar(
        comparison,
        x="Category",
        y=["Original", "Simulated"],
        barmode="group",
        title="Original vs Simulated Expenses",
        color_discrete_sequence=[
            "#B58C81",
            "#D4B483"
        ]
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


def render_ai_advisor(
    expenses,
    analysis,
    budget,
    days,
    travelers
):

    st.subheader("AtlasMind Budget Advisor")

    st.caption(
        "Get personalized cost-saving suggestions "
        "based on your current expenses."
    )

    itinerary = st.session_state.get("itinerary")

    destination = (
        itinerary.destination
        if itinerary is not None
        else "Not specified"
    )

    context = {
        "destination": destination,
        "budget": budget,
        "days": days,
        "travelers": travelers,
        "expenses": expenses,
        "analysis": analysis
    }

    if st.button(
        "Optimize My Budget",
        use_container_width=True
    ):

        prompt = f"""
        Analyze the following travel budget.

        Destination: {destination}
        Total budget: INR {budget}
        Duration: {days} days
        Travelers: {travelers}

        Expense breakdown:
        {expenses}

        Calculated budget analysis:
        {analysis}

        Provide:
        1. A brief affordability assessment.
        2. The largest spending categories.
        3. Five practical cost-saving strategies.
        4. Suggestions for maintaining travel quality.
        5. Emergency reserve recommendations.

        Treat the provided calculations as authoritative.
        Do not invent verified prices or guaranteed savings.
        Clearly label hypothetical savings as estimates.
        Use concise, well-formatted Markdown.
        """

        with st.spinner(
            "AtlasMind is analyzing your expenses..."
        ):

            try:

                advice = generate_ai_response(prompt)

                st.session_state["budget_advice"] = advice
                st.session_state["budget_advice_context"] = context

            except Exception:

                st.error(
                    "Unable to generate budget advice. "
                    "Please try again."
                )

    if "budget_advice" in st.session_state:

        if st.session_state.get(
            "budget_advice_context"
        ) == context:

            st.markdown(
                st.session_state["budget_advice"]
            )

        else:

            st.info(
                "Your budget has changed. Generate new "
                "recommendations for the updated expenses."
            )
