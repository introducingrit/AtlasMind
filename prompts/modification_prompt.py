
import json


def build_modification_prompt(
    itinerary,
    instruction,
    budget
):

    itinerary_data = itinerary.model_dump(
        mode="json"
    )

    schema = type(itinerary).model_json_schema()

    return f"""
You are AtlasMind's intelligent itinerary editor.

Modify the existing itinerary according to
the user's requested changes.

ORIGINAL ITINERARY:
{json.dumps(itinerary_data, ensure_ascii=False, indent=2)}

USER REQUEST:
{json.dumps(instruction, ensure_ascii=False)}

TOTAL BUDGET:
INR {budget}

REQUIREMENTS:

- Preserve the original destination.
- Preserve the original trip duration, start and end dates, departure city,
  selected transport mode and round-trip fare estimate exactly.
- Never add the same intercity fare to daily activity costs.
- Modify only the relevant activities.
- Preserve unaffected days wherever possible.
- Maintain realistic activity schedules.
- Avoid unnecessary transportation.
- Keep all costs non-negative.
- Recalculate estimated expenses.
- Respect the user's budget where possible.
- Do not invent confirmed prices or bookings.
- Do not claim that changes have been applied.
- Return the complete revised itinerary.
- Return only valid JSON without Markdown.

JSON SCHEMA:
{json.dumps(schema, indent=2)}
"""
