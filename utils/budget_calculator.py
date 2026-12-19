
def extract_itinerary_expenses(itinerary):

    expenses = {
        "Accommodation": itinerary.accommodation_cost,
        "Food": 0,
        "Transport": 0,
        "Round-trip fares": itinerary.round_trip_fare,
        "Sightseeing": 0,
        "Shopping": 0,
        "Other": 0,
        "Miscellaneous": itinerary.miscellaneous_cost
    }

    for day in itinerary.days:

        for activity in day.activities:

            category = activity.category.title()

            expenses[category] = (
                expenses.get(category, 0)
                + activity.estimated_cost
            )

    return expenses


def calculate_budget(
    expenses,
    budget,
    days,
    travelers,
    reserve_percentage=10
):

    if budget <= 0 or days <= 0 or travelers <= 0:
        raise ValueError("Invalid budget parameters.")

    if not 0 <= reserve_percentage <= 100:
        raise ValueError("Invalid reserve percentage.")

    if any(cost < 0 for cost in expenses.values()):
        raise ValueError("Expenses cannot be negative.")

    total = sum(expenses.values())

    reserve = round(
        budget * reserve_percentage / 100
    )

    allocated = total + reserve
    remaining = budget - allocated

    utilization = allocated / budget * 100

    if utilization > 100:
        status = "Over Budget"

    elif utilization >= 90:
        status = "Tight Budget"

    else:
        status = "Within Budget"

    return {
        "total_expenses": total,
        "emergency_reserve": reserve,
        "total_allocated": allocated,
        "remaining_budget": remaining,
        "utilization": round(utilization, 2),
        "cost_per_person": round(total / travelers, 2),
        "cost_per_day": round(total / days, 2),
        "cost_per_person_per_day": round(
            total / (days * travelers), 2
        ),
        "status": status
    }


def simulate_expenses(expenses, adjustments):

    simulated = {}

    for category, amount in expenses.items():

        percentage = adjustments.get(category, 0)

        simulated[category] = max(
            0,
            round(amount * (1 + percentage / 100))
        )

    return simulated
