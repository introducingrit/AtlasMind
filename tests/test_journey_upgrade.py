from datetime import date
import json
from types import SimpleNamespace

import pytest
import requests

from modules.schemas import Itinerary, TransportEstimate
from services import geocoding_service as geo
from services import groq_service
from services.itinerary_editor import calculate_itinerary_total, validate_revision
from utils.budget_calculator import extract_itinerary_expenses
from utils.map_builder import build_itinerary_map
from utils.trip_dates import trip_duration, day_label
from utils.pdf_exporter import generate_itinerary_pdf
from prompts.itinerary_prompt import build_itinerary_prompt


def sample():
    return Itinerary(
        destination="Kyoto, Japan", duration=2, summary="Test trip",
        origin="Kolkata, India", start_date=date(2027, 1, 31), end_date=date(2027, 2, 1),
        transport_mode="Flight",
        transport_estimate=TransportEstimate(mode="Flight", outbound_fare=11000,
            return_fare=12000, notes="Indicative fare for the whole party."),
        accommodation_cost=5000, miscellaneous_cost=1000,
        days=[{"day": i, "title": f"Day {i}", "activities": [
            {"time": "09:00", "name": "Temple", "location": "Kyoto",
             "description": "Visit", "estimated_cost": 1000, "category": "sightseeing"}]}
              for i in (1, 2)],
        travel_tips=[], local_food=[], budget_exclusions=[]
    )


def test_inclusive_dates_cross_month():
    assert trip_duration(date(2027, 1, 31), date(2027, 2, 1)) == 2
    assert trip_duration(date(2027, 2, 1), date(2027, 2, 1)) == 1
    assert day_label(sample(), 2) == "Day 2 · 01 Feb 2027"


@pytest.mark.parametrize("start,end", [
    (date(2027, 2, 2), date(2027, 2, 1)),
    (date(2027, 1, 1), date(2027, 1, 15)),
    (None, date(2027, 2, 1)),
])
def test_invalid_date_range(start, end):
    with pytest.raises(ValueError):
        trip_duration(start, end)


def test_fares_included_once_in_all_totals():
    trip = sample()
    assert trip.round_trip_fare == 23000
    assert trip.total_estimated_cost == 31000
    expenses = extract_itinerary_expenses(trip)
    assert expenses["Round-trip fares"] == 23000
    assert expenses["Transport"] == 0
    assert sum(expenses.values()) == trip.total_estimated_cost == calculate_itinerary_total(trip)
    assert Itinerary.model_validate_json(trip.model_dump_json()) == trip
    assert generate_itinerary_pdf(trip, 35000, 1).startswith(b"%PDF")


def test_old_itinerary_compatible():
    data = sample().model_dump()
    for key in ("origin", "start_date", "end_date", "transport_estimate", "transport_mode"):
        data.pop(key)
    itinerary = Itinerary.model_validate(data)
    assert itinerary.round_trip_fare == 0
    assert itinerary.total_estimated_cost == 8000


def test_schema_rejects_mismatched_dates_and_negative_fares():
    data = sample().model_dump()
    data["end_date"] = date(2027, 2, 2)
    with pytest.raises(ValueError):
        Itinerary.model_validate(data)
    with pytest.raises(ValueError):
        TransportEstimate(mode="Flight", outbound_fare=-1, return_fare=1, notes="Test")


def test_revision_preserves_fares():
    original = sample()
    revised = original.model_copy(update={"transport_estimate": None})
    with pytest.raises(ValueError):
        validate_revision(original, revised)


def test_prompt_has_origin_dates_and_transport():
    prompt = build_itinerary_prompt("Kyoto", 2, 35000, origin="Kolkata",
        start_date=date(2027, 1, 31), end_date=date(2027, 2, 1), transport_mode="Flight")
    for expected in ("Kolkata", "2027-01-31", "2027-02-01", "Flight", "outbound_fare", "return_fare"):
        assert expected in prompt


def test_ai_cannot_change_user_origin_or_dates(monkeypatch):
    data = sample().model_dump(mode="json")
    data.update(origin="Wrong origin", start_date="2000-01-01", end_date="2000-01-02")
    response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(data)))])
    monkeypatch.setattr(groq_service.client.chat.completions, "create", lambda **kwargs: response)
    trip = groq_service.generate_itinerary("Kyoto, Japan", 2, 35000,
        origin="Kolkata, India", start_date=date(2027, 1, 31), end_date=date(2027, 2, 1), transport_mode="Flight")
    assert trip.origin == "Kolkata, India"
    assert trip.start_date == date(2027, 1, 31)
    assert trip.round_trip_fare == 23000


def test_india_country_map_without_network(monkeypatch):
    def failure(*args, **kwargs):
        raise AssertionError("India fallback should not need a network call")
    monkeypatch.setattr(geo.requests, "get", failure)
    center = geo.geocode_location("India")
    assert center["precision"] == "country"
    assert (center["latitude"], center["longitude"]) == (20, 77)
    assert "leaflet@1.9.4" in build_itinerary_map(center, [])


def test_fallback_geocoding_and_cache(monkeypatch, tmp_path):
    monkeypatch.setattr(geo, "CACHE_PATH", tmp_path / "cache.db")
    def fail(location):
        raise requests.ConnectionError("Unavailable")
    monkeypatch.setattr(geo, "open_meteo_lookup", fail)
    result = geo.coordinate_result(35, 135, "Kyoto", "Nominatim")
    calls = []
    def fallback(location):
        calls.append(location)
        return result
    monkeypatch.setattr(geo, "nominatim_lookup", fallback)
    assert geo.geocode_location("Kyoto, Japan") == result
    assert geo.geocode_location("Kyoto, Japan") == result
    assert calls == ["Kyoto, Japan"]


def test_geocoding_failure_returns_none(monkeypatch, tmp_path):
    monkeypatch.setattr(geo, "CACHE_PATH", tmp_path / "cache.db")
    def fail(location):
        raise requests.Timeout()
    monkeypatch.setattr(geo, "open_meteo_lookup", fail)
    monkeypatch.setattr(geo, "nominatim_lookup", fail)
    assert geo.geocode_location("Somewhere") is None
    assert geo.geocode_location("Some attraction", attraction=True) is None


def test_leaflet_payload_escapes_markup():
    center = geo.coordinate_result(20, 77, "</script><script>alert(1)</script>", "manual")
    html = build_itinerary_map(center, [])
    assert "</script><script>alert(1)</script>" not in html
    assert "\\u003c/script" in html
    assert "textContent" in html


def test_city_geocoding_matches_country(monkeypatch):
    result = {"results": [
        {"name": "Kyoto", "country": "United States", "latitude": 40, "longitude": -80},
        {"name": "Kyoto", "country": "Japan", "latitude": 35, "longitude": 135},
    ]}
    response = SimpleNamespace(raise_for_status=lambda: None, json=lambda: result)
    monkeypatch.setattr(geo.requests, "get", lambda *args, **kwargs: response)
    assert geo.open_meteo_lookup("Kyoto, Japan")["latitude"] == 35
    assert geo.open_meteo_lookup("Kyoto, France") is None
