
import json
from modules.schemas import Itinerary


def build_itinerary_prompt(
    destination,
    days,
    budget,
    travelers=1,
    interests=None,
    travel_style="Balanced",
    origin="", start_date=None, end_date=None, transport_mode="AI Recommended"
):
    interests = interests or ["Culture", "Nature"]

    preferences = {
        "origin": origin,
        "destination": destination,
        "start_date": str(start_date) if start_date else None,
        "end_date": str(end_date) if end_date else None,
        "transport_mode": transport_mode,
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
- If an origin is provided, populate transport_estimate with an appropriate
  mode (respect the requested mode if feasible), outbound_fare, return_fare,
  and notes explaining route, assumptions, and uncertainty.
- Both fares are INR totals for ALL travelers, not per-person amounts.
  Do not assume zero for either leg unless there is a plausible explanation.
- Count intercity travel from origin to destination and back ONLY in
  transport_estimate; daily transport activities may describe these legs
  but must have zero additional cost for those same fares.
- Include local transfers and local transport in daily activities.
- Plan departure/arrival/return realistically within the chosen dates;
  account for travel time, and flag impractical date or transport preferences.
- If origin is absent, leave transport_estimate null and exclude intercity fares.
- Do not double-count accommodation, transport or miscellaneous costs.
- Clearly identify expenses excluded from the budget.
- Do not invent confirmed opening hours, live prices,
  availability or transport schedules.

OUTPUT RULES:
Return only a valid JSON object.
Do not include Markdown or code fences.

Follow this JSON schema exactly:

{json.dumps(schema, indent=2)}
"""
