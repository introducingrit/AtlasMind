
from pydantic import BaseModel, Field, model_validator
from typing import Literal


class Activity(BaseModel):
    time: str
    name: str
    location: str
    description: str
    estimated_cost: int = Field(ge=0)
    category: Literal[
        "food",
        "transport",
        "sightseeing",
        "shopping",
        "other"
    ]


class DayPlan(BaseModel):
    day: int = Field(ge=1)
    title: str
    activities: list[Activity] = Field(min_length=1)

    @property
    def total_cost(self) -> int:
        return sum(
            activity.estimated_cost
            for activity in self.activities
        )


class Itinerary(BaseModel):
    destination: str
    duration: int = Field(ge=1, le=30)
    summary: str
    accommodation_cost: int = Field(ge=0)
    miscellaneous_cost: int = Field(ge=0)
    days: list[DayPlan]
    travel_tips: list[str]
    local_food: list[str]
    budget_exclusions: list[str]

    @property
    def total_estimated_cost(self) -> int:
        return (
            self.accommodation_cost
            + self.miscellaneous_cost
            + sum(day.total_cost for day in self.days)
        )

    @model_validator(mode="after")
    def validate_days(self):
        expected = list(range(1, self.duration + 1))
        actual = [day.day for day in self.days]

        if actual != expected:
            raise ValueError(
                "Itinerary days must match the trip duration."
            )

        return self

class DestinationRecommendation(BaseModel):
    name: str
    country: str
    description: str

    match_score: int = Field(ge=0, le=100)

    estimated_min_cost: int = Field(ge=0)
    estimated_max_cost: int = Field(ge=0)

    recommended_days: int = Field(ge=1, le=30)

    best_time_to_visit: str
    highlights: list[str]
    reasons_to_visit: list[str]

    travel_category: Literal[
        "Domestic",
        "International"
    ]

    @model_validator(mode="after")
    def validate_cost_range(self):
        if self.estimated_min_cost > self.estimated_max_cost:
            raise ValueError("Invalid estimated cost range.")

        return self


class DestinationResults(BaseModel):
    summary: str

    destinations: list[DestinationRecommendation] = Field(
        min_length=1,
        max_length=6
    )
