
from services.itinerary_editor import (
    calculate_itinerary_total
)


def compare_itineraries(original, revised):

    original_total = calculate_itinerary_total(
        original
    )

    revised_total = calculate_itinerary_total(
        revised
    )

    changes = []

    for old_day, new_day in zip(
        original.days,
        revised.days
    ):

        old_activities = {
            activity.name
            for activity in old_day.activities
        }

        new_activities = {
            activity.name
            for activity in new_day.activities
        }

        removed = sorted(
            old_activities - new_activities
        )

        added = sorted(
            new_activities - old_activities
        )

        old_cost = sum(
            activity.estimated_cost
            for activity in old_day.activities
        )

        new_cost = sum(
            activity.estimated_cost
            for activity in new_day.activities
        )

        changed = (
            old_day.model_dump()
            != new_day.model_dump()
        )

        changes.append({
            "day": old_day.day,
            "added": added,
            "removed": removed,
            "original_cost": old_cost,
            "revised_cost": new_cost,
            "savings": old_cost - new_cost,
            "changed": changed
        })

    return {
        "original_total": original_total,
        "revised_total": revised_total,
        "total_savings": (
            original_total - revised_total
        ),
        "days_modified": sum(
            item["changed"]
            for item in changes
        ),
        "daily_changes": changes
    }
