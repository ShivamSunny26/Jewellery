from datetime import datetime

from app.core.timeutils import ist_date, ist_input_to_utc_naive, utc_iso


def test_utc_timestamp_serializes_with_explicit_z():
    assert utc_iso(datetime(2026, 12, 10, 7, 30, 0)) == "2026-12-10T07:30:00Z"


def test_utc_timestamp_maps_to_ist_calendar_day():
    # 20:00 UTC is already the next calendar day in India.
    assert ist_date(datetime(2026, 12, 10, 20, 0, 0)).isoformat() == "2026-12-11"


def test_naive_schedule_input_is_interpreted_as_ist():
    # 12:00 IST equals 06:30 UTC.
    assert ist_input_to_utc_naive(datetime(2026, 12, 10, 12, 0, 0)) == datetime(2026, 12, 10, 6, 30, 0)


def test_offset_aware_schedule_input_is_converted_to_utc():
    value = datetime.fromisoformat("2026-12-10T12:00:00+05:30")
    assert ist_input_to_utc_naive(value) == datetime(2026, 12, 10, 6, 30, 0)
