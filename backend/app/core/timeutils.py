"""Consistent UTC storage and IST presentation helpers."""
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

UTC = timezone.utc
IST = ZoneInfo("Asia/Kolkata")


def utcnow() -> datetime:
    """Return a naive UTC datetime for the existing DateTime database columns."""
    return datetime.now(UTC).replace(tzinfo=None)


def as_utc_aware(value: datetime) -> datetime:
    """Interpret naive database values as UTC and return an aware UTC datetime."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def utc_iso(value: datetime | None) -> str | None:
    """Serialize a database timestamp with an explicit UTC marker."""
    if value is None:
        return None
    return as_utc_aware(value).isoformat(timespec="seconds").replace("+00:00", "Z")


def ist_date(value: datetime) -> date:
    """Return the calendar date seen in India for a UTC database timestamp."""
    return as_utc_aware(value).astimezone(IST).date()


def ist_input_to_utc_naive(value: datetime) -> datetime:
    """Convert input to naive UTC; naive input is assumed to be IST."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=IST)
    return value.astimezone(UTC).replace(tzinfo=None)
