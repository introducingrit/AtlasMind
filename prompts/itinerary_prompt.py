
import json
from modules.schemas import Itinerary


def build_itinerary_prompt(
    destination,
    days,
    budget,
    travelers=1,
    interests=None,
    travel_style="Balanced"
):
    interests = interests or ["Culture", "Nature"]

    preferences = {
        "destination": destination,
        "duration": days,
        "budget_inr": budget,
        "travelers": travelers,
        "interests": interests,
        "travel_style": travel_style
    }

    schema = Itinerary.model_json_schema()

    return f"""
You are AtlasMind, an intelligent travel planning engine.

Create a personalized travel itinerary based on
the following user preferences.

USER PREFERENCES:
{json.dumps(preferences, indent=2)}

REQUIREMENTS:
- Generate exactly {days} days.
- Personalize activities according to interests.
- Organize activities in a realistic chronological order.
- Group nearby attractions to reduce travel time.
- Include local cuisine and cultural experiences.
- Provide practical travel tips.
- Express all costs in Indian Rupees (INR).
- Costs must cover all {travelers} travelers.
- Treat all prices as approximate estimates.
- Try to stay within the total budget of INR {budget}.
- If the budget is unrealistic, explain this in the summary.
- Do not double-count accommodation or miscellaneous costs.
- Clearly identify expenses excluded from the budget.
- Do not invent confirmed opening hours, live prices,
  availability or transport schedules.

OUTPUT RULES:
Return only a valid JSON object.
Do not include Markdown or code fences.

Follow this JSON schema exactly:

{json.dumps(schema, indent=2)}
"""
