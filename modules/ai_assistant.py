"""AtlasMind Concierge — the existing context-aware streaming AI, refined UI."""
import json
import streamlit as st
from html import escape

from services.copilot_service import stream_copilot_response
from utils.context_manager import get_travel_context

WELCOME_MESSAGE = (
    "Welcome to AtlasMind. I can help you discover destinations, refine "
    "your itinerary, plan your budget or prepare for your next journey. "
    "Where would you like to begin?"
)


def initialize_chat():
    if "copilot_messages" not in st.session_state:
        clear_conversation()


def clear_conversation():
    st.session_state["copilot_messages"] = [
        {"role": "assistant", "content": WELCOME_MESSAGE}
    ]
    st.session_state.pop("copilot_pending_prompt", None)


def select_prompt(prompt):
    st.session_state["copilot_pending_prompt"] = prompt


def render_ai_assistant():
    initialize_chat()
    context = get_travel_context()
    itinerary = st.session_state.get("itinerary")
    st.html("""
    <div class="copilot-hero">
      <h1>Your AI concierge.</h1>
      <p>Considered recommendations, personal itineraries, and answers to your travel questions.</p>
    </div>
    """)

    conversation, sidebar = st.columns([2.15, 1], gap="large")
    # Render the right column first so quick prompts are ready on the same rerun.
    with sidebar:
        with st.container(border=True):
            st.subheader("Journey context")
            if itinerary:
                st.html(f'<div class="active-trip"><h3>{escape(itinerary.destination)}</h3>'
                        f'<p>{itinerary.duration} days · {context["preferences"]["travelers"]} traveler(s)</p></div>')
                st.metric("Trip budget", f"₹{context['preferences']['budget']:,}")
            else:
                st.caption("No active itinerary. Ask for general travel advice, or create a trip first.")
            with st.expander("Connected information"):
                if "itinerary" in context:
                    st.write("Itinerary")
                if "budget_planner" in context:
                    st.write("Budget planner")
                if "weather" in context:
                    st.write("Retrieved weather data")
                st.write("Travel preferences")
            st.button("Refine itinerary →",
                      on_click=lambda: st.session_state.update({"navigation": "✨ Itinerary Editor"}),
                      use_container_width=True)
        with st.container(border=True):
            st.subheader("Suggested questions")
            suggestions = [
                ("Spend more thoughtfully", "How can I reduce my travel expenses?"),
                ("Packing checklist", "Create a personalized packing checklist."),
                ("Local dining", "Recommend local food experiences."),
                ("Weather advice", "What weather-related precautions should I consider?"),
                ("Refine my itinerary", "Suggest improvements to my itinerary."),
                ("Hidden gems", "Suggest lesser-known places to explore."),
            ]
            for i, (label, prompt) in enumerate(suggestions):
                st.button(label, key=f"copilot_suggestion_{i}", on_click=select_prompt,
                          args=(prompt,), use_container_width=True)
        st.button("Clear conversation", on_click=clear_conversation, use_container_width=True)
        st.download_button("Export conversation",
                           data=json.dumps(st.session_state["copilot_messages"], ensure_ascii=False, indent=2),
                           file_name="atlasmind_conversation.json", mime="application/json",
                           use_container_width=True)
    with conversation:
        st.subheader("Conversation")
        messages = st.session_state["copilot_messages"]
        for message in messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        typed = st.chat_input("Ask AtlasMind about your journey")
        prompt = typed or st.session_state.pop("copilot_pending_prompt", None)
        if prompt:
            # Remove a queued quick prompt when a typed prompt takes precedence.
            st.session_state.pop("copilot_pending_prompt", None)
            messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            with st.chat_message("assistant"):
                try:
                    response = st.write_stream(stream_copilot_response(messages, context))
                    if response:
                        messages.append({"role": "assistant", "content": response})
                except Exception:
                    st.error("Unable to generate a response. Please try again.")
        st.caption("AI recommendations may contain errors. Verify important travel details before booking.")
