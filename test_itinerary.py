
from services.groq_service import generate_itinerary

try:
    itinerary = generate_itinerary(
        destination="Kyoto, Japan",
        days=3,
        budget=30000,
        travelers=1,
        interests=[
            "Culture",
            "Nature",
            "Local Food"
        ],
        travel_style="Budget Friendly"
    )

    print("\n===== ATLASMIND ITINERARY =====\n")

    print("Destination:", itinerary.destination)
    print("Duration:", itinerary.duration)
    print("Summary:", itinerary.summary)

    for day in itinerary.days:
        print(f"\nDAY {day.day}: {day.title}")

        for activity in day.activities:
            print(
                f"{activity.time} | "
                f"{activity.name} | "
                f"Rs. {activity.estimated_cost}"
            )

        print(f"Daily total: Rs. {day.total_cost}")

    print("\nAccommodation:", itinerary.accommodation_cost)
    print("Miscellaneous:", itinerary.miscellaneous_cost)
    print("Total cost:", itinerary.total_estimated_cost)

    remaining = 30000 - itinerary.total_estimated_cost

    if remaining >= 0:
        print("Remaining budget:", remaining)
    else:
        print("Over budget by:", abs(remaining))

    print("\nJSON validation successful!")

except Exception as e:
    print(e)
