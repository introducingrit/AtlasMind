
import streamlit as st
import json

from services.copilot_service import (
    stream_copilot_response
)

from utils.context_manager import (
    get_travel_context
)


WELCOME_MESSAGE = (
    "Hello, explorer! 🌍 I'm AtlasMind Copilot, "
    "your intelligent travel companion.\n\n"
    "Ask me about destinations, itineraries, "
    "budgets, packing, local food or ways "
    "to improve your journey."
)


def initialize_chat():

    if "copilot_messages" not in st.session_state:

        st.session_state["copilot_messages"] = [
            {
                "role": "assistant",
                "content": WELCOME_MESSAGE
            }
        ]


def clear_conversation():

    st.session_state["copilot_messages"] = [
        {
            "role": "assistant",
            "content": WELCOME_MESSAGE
        }
    ]

    st.session_state.pop(
        "copilot_pending_prompt", None
    )


def select_prompt(prompt):

    st.session_state[
        "copilot_pending_prompt"
    ] = prompt


def render_ai_assistant():

    initialize_chat()

    
    st.html("""
<div class="copilot-hero">

    <div class="atlas-eyebrow">
        ✦ ATLASMIND INTELLIGENCE
    </div>

    <h1>Meet your AI Copilot.</h1>

    <p>
        Your personal travel companion.
        Ask questions, discover hidden gems,
        optimize your budget and redesign
        your journey.
    </p>

    <div class="atlas-hero-tags">
        <span>🧠 Context Aware</span>
        <span>⚡ Streaming AI</span>
        <span>🌍 Travel Intelligence</span>
    </div>

</div>
""")

    st.button(
        "✨ Modify My Itinerary",
        on_click=lambda: st.session_state.update(
            {"navigation": "✨ Itinerary Editor"}
        ),
        use_container_width=True
    )

    context = get_travel_context()

    itinerary = st.session_state.get(
        "itinerary"
    )

    with st.container(border=True):

        if itinerary is not None:

            st.success(
                "🟢 Active trip context connected"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Destination",
                itinerary.destination
            )

            col2.metric(
                "Duration",
                f"{itinerary.duration} days"
            )

            col3.metric(
                "Travelers",
                context["preferences"]["travelers"]
            )

        else:

            st.info(
                "General travel assistant mode. "
                "Generate an itinerary to enable "
                "personalized trip assistance."
            )

        with st.expander(
            "🔗 Connected information"
        ):

            if "itinerary" in context:
                st.write("✅ AI Itinerary")

            if "budget_planner" in context:
                st.write("✅ Budget Planner")

            if "weather" in context:
                st.write("✅ Retrieved Weather Data")

            st.write("✅ Travel Preferences")

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "🗑️ Clear Conversation",
            on_click=clear_conversation,
            use_container_width=True
        )

    with col2:

        st.download_button(
            "📥 Export Conversation",
            data=json.dumps(
                st.session_state[
                    "copilot_messages"
                ],
                ensure_ascii=False,
                indent=2
            ),
            file_name="atlasmind_conversation.json",
            mime="application/json",
            use_container_width=True
        )

    st.divider()

    st.subheader("✨ Quick Suggestions")

    suggestions = [
        (
            "💰 Save Money",
            "How can I reduce my travel expenses?"
        ),
        (
            "🎒 Packing List",
            "Create a personalized packing checklist."
        ),
        (
            "🍜 Local Food",
            "Recommend local food experiences."
        ),
        (
            "🌦️ Weather Advice",
            "What weather-related precautions "
            "should I consider?"
        ),
        (
            "🗺️ Improve Itinerary",
            "Suggest improvements to my itinerary."
        ),
        (
            "💎 Hidden Gems",
            "Suggest lesser-known places to explore."
        )
    ]

    columns = st.columns(3)

    for index, (label, prompt) in enumerate(
        suggestions
    ):

        with columns[index % 3]:

            st.button(
                label,
                key=f"copilot_suggestion_{index}",
                on_click=select_prompt,
                args=(prompt,),
                use_container_width=True
            )

    st.divider()

    for message in st.session_state[
        "copilot_messages"
    ]:

        avatar = (
            "🤖"
            if message["role"] == "assistant"
            else "🧑"
        )

        with st.chat_message(
            message["role"],
            avatar=avatar
        ):

            st.markdown(message["content"])

    typed_prompt = st.chat_input(
        "Ask AtlasMind anything about your journey..."
    )

    suggested_prompt = st.session_state.pop(
        "copilot_pending_prompt",
        None
    )

    prompt = typed_prompt or suggested_prompt

    if prompt:

        st.session_state[
            "copilot_messages"
        ].append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message(
            "user",
            avatar="🧑"
        ):

            st.markdown(prompt)

        with st.chat_message(
            "assistant",
            avatar="🤖"
        ):

            try:

                response = st.write_stream(
                    stream_copilot_response(
                        conversation=st.session_state[
                            "copilot_messages"
                        ],
                        context=context
                    )
                )

                if response:

                    st.session_state[
                        "copilot_messages"
                    ].append({
                        "role": "assistant",
                        "content": response
                    })

            except Exception:

                st.error(
                    "AtlasMind could not generate "
                    "a response. Please try again."
                )

    st.caption(
        "AI recommendations may contain errors. "
        "Verify important travel information "
        "before making bookings."
    )
