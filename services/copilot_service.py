
from services.groq_service import (
    client,
    MODEL_NAME
)

from prompts.copilot_prompt import (
    build_copilot_prompt
)


def stream_copilot_response(
    conversation,
    context
):

    messages = [
        {
            "role": "system",
            "content": build_copilot_prompt(
                context
            )
        }
    ]

    # Limit conversation history to reduce
    # token usage and API costs.

    for message in conversation[-12:]:

        if message["role"] in [
            "user",
            "assistant"
        ]:

            messages.append({
                "role": message["role"],
                "content": message["content"]
            })

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.5,
        max_completion_tokens=4096,
        stream=True
    )

    for chunk in response:

        if not chunk.choices:
            continue

        content = (
            chunk.choices[0].delta.content
        )

        if content:
            yield content
