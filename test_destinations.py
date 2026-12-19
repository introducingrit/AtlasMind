
from services.groq_service import recommend_destinations


try:
    results = recommend_destinations(
        budget=75000,
        days=5,
        travelers=1,
        interests=["Nature", "Culture", "Photography"],
        travel_type="International",
        month="October",
        origin="Kolkata, India"
    )

    print("\n===== ATLASMIND DESTINATION EXPLORER =====\n")

    print(results.summary)

    for index, destination in enumerate(
        results.destinations,
        start=1
    ):

        print(f"\n{index}. {destination.name}")
        print("Country:", destination.country)
        print("Match score:", destination.match_score)

        print(
            f"Estimated budget: "
            f"Rs. {destination.estimated_min_cost:,} - "
            f"Rs. {destination.estimated_max_cost:,}"
        )

        print("Recommended days:", destination.recommended_days)
        print("Best time:", destination.best_time_to_visit)
        print("Highlights:", ", ".join(destination.highlights))
        print("Description:", destination.description)

    print("\nDestination validation successful!")

except Exception as e:
    print(e)
