
from services.groq_service import generate_ai_response

prompt = """
Create a short 3-day travel itinerary for Kyoto, Japan.

Budget: INR 30,000
Interests: Culture, nature and local food.

Provide day-wise activities and estimated expenses.
Clearly mention what the budget includes.
"""

try:
    result = generate_ai_response(prompt)

    print("\n===== ATLASMIND AI RESPONSE =====\n")
    print(result)

except Exception as e:
    print(e)
