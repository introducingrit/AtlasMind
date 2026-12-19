from datetime import date

from components.journey_calendar import scheduled_days, calendar_markup
from components.luxe import photo_background


def test_calendar_crosses_month_safely():
    dates = scheduled_days(date(2027, 1, 30), 4)
    assert dates[-1] == date(2027, 2, 2)
    assert len(dates) == 4


def test_calendar_without_start_date():
    assert scheduled_days(None, 3) == []


def test_calendar_marks_journey_dates():
    dates = scheduled_days(date(2027, 1, 2), 3)
    html = calendar_markup(date(2027, 1, 1), dates)
    assert "January 2027" in html
    assert html.count("calendar-day travel") == 3


def test_valid_image_background():
    css = photo_background({"url": "https://images.unsplash.com/photo-test?w=1000&fit=crop"})
    assert "https://images.unsplash.com/photo-test" in css
    assert "&amp;" in css


def test_invalid_image_background():
    css = photo_background({"url": "https://other.example/photo.jpg"})
    assert "url(" not in css
    assert "#305245" in css
