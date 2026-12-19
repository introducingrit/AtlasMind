
from services.copilot_service import (
    stream_copilot_response
)


context = {
    "preferences": {
        "destination": "Kyoto, Japan",
        "days": 3,
        "budget": 30000,
        "travelers": 1,
        "interests": [
            "Culture",
            "Nature",
            "Local Food"
        ]
    }
}

conversation = [
    {
        "role": "user",
        "content": (
            "Suggest three ways to save money "
            "on my trip."
        )
    }
]

print("\n===== ATLASMIND COPILOT =====\n")

try:

    response = ""

    for chunk in stream_copilot_response(
        conversation,
        context
    ):

        print(
            chunk,
            end="",
            flush=True
        )

        response += chunk

    assert response.strip()

    print("\n\nCopilot streaming test successful!")

except Exception as e:

    print("\nTest failed:", e)

