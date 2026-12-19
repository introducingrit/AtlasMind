
from utils.budget_calculator import (
    calculate_budget,
    simulate_expenses
)

expenses = {
    "Accommodation": 9000,
    "Food": 6000,
    "Transport": 4000,
    "Sightseeing": 3000,
    "Miscellaneous": 2000
}

result = calculate_budget(
    expenses=expenses,
    budget=30000,
    days=3,
    travelers=1,
    reserve_percentage=10
)

assert result["total_expenses"] == 24000
assert result["emergency_reserve"] == 3000
assert result["remaining_budget"] == 3000
assert result["utilization"] == 90.0

simulated = simulate_expenses(
    expenses,
    {
        "Accommodation": -20,
        "Food": -10
    }
)

assert simulated["Accommodation"] == 7200
assert simulated["Food"] == 5400
assert sum(simulated.values()) == 21600

for key, value in result.items():
    print(f"{key}: {value}")

print("\nSimulated expenses:", simulated)

print("\nAll budget calculation tests passed!")
