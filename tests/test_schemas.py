
import pytest

from pydantic import ValidationError
from modules.schemas import Activity


def test_valid_activity():

    activity = Activity(
        time="09:00 AM",
        name="Museum Visit",
        location="City Museum",
        description="Explore the museum.",
        estimated_cost=500,
        category="sightseeing"
    )

    assert activity.estimated_cost == 500


def test_negative_activity_cost():

    with pytest.raises(ValidationError):

        Activity(
            time="09:00 AM",
            name="Museum Visit",
            location="City Museum",
            description="Explore the museum.",
            estimated_cost=-500,
            category="sightseeing"
        )
