
from utils.budget_calculator import calculate_budget


def test_budget_calculation():

    result = calculate_budget(
        expenses={
            "Food": 5000,
            "Transport": 5000
        },
        budget=20000,
        days=5,
        travelers=2,
        reserve_percentage=10
    )

    assert result["total_expenses"] == 10000

    assert result["remaining_budget"] >= 0


def test_over_budget():

    result = calculate_budget(
        expenses={"Food": 25000},
        budget=20000,
        days=5,
        travelers=1,
        reserve_percentage=0
    )

    assert result["remaining_budget"] < 0

    assert result["status"] == "Over Budget"
