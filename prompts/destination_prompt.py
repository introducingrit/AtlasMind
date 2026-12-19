
import json

from modules.schemas import DestinationResults


def build_destination_prompt(
    budget,
    days,
    travelers,
    interests,
    travel_type,
    month,
    origin, start_date=None, end_date=None
):

    preferences = {
        "origin": origin,
        "start_date": str(start_date) if start_date else None,
        "end_date": str(end_date) if end_date else None,
        "total_budget_inr": budget,
        "duration_days": days,
        "travelers": travelers,
        "interests": interests,
        "travel_type": travel_type,
        "travel_month": month
    }

    schema = DestinationResults.model_json_schema()

    return f"""
You are AtlasMind's intelligent destination
recommendation engine.

Recommend 4 to 6 suitable travel destinations.

USER PREFERENCES:
{json.dumps(preferences, indent=2)}

REQUIREMENTS:

- Match destinations to the user's interests.
- Respect domestic or international preferences.
- Consider the requested date range, season and travel month.
- Consider the trip duration.
- Include popular destinations and hidden gems.
- Estimate total trip costs in INR for all travelers.
- Include estimated round-trip transport from origin,
  accommodation, food and activities.
- Prefer destinations within the requested budget.
- Explain any significant budget limitations.
- Assign a heuristic preference match score from 0 to 100.
- Sort destinations by match score in descending order.
- Provide realistic reasons for each recommendation.
- Do not claim live prices or confirmed availability.
- Do not invent current visa or entry requirements.

Return only valid JSON.
Do not include Markdown.

JSON SCHEMA:
{json.dumps(schema, indent=2)}
"""
