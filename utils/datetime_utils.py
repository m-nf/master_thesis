"""Shared datetime parsing and formatting helpers.

These utilities keep datetime handling consistent between the GUI and server.
All conversions assume UTC as the canonical timezone.
"""
from __future__ import annotations

from datetime import datetime
from typing import Union

import constants

# Cache format strings locally for convenience
_PY_FORMAT = constants.PYTHON_DATETIME_FORMAT
_TIMEZONE = constants.DATETIME_TIMEZONE


def _ensure_utc(dt: datetime) -> datetime:
    """Return a timezone-aware datetime normalized to UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=_TIMEZONE)
    return dt.astimezone(_TIMEZONE)


def parse_datetime_string(value: str) -> datetime:
    """Parse a datetime string using the shared application format.

    Accepts the canonical ``dd/MM/yyyy hh:mm:ss`` representation or legacy ISO inputs.
    The returned datetime is always timezone-aware and normalized to UTC.
    """
    value = value.strip()
    if not value:
        raise ValueError("Date cannot be empty")

    try:
        parsed = datetime.strptime(value, _PY_FORMAT)
        return parsed.replace(tzinfo=_TIMEZONE)
    except ValueError as first_error:
        # Fallback for legacy ISO inputs persisted in the database
        try:
            parsed_iso = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as second_error:
            raise ValueError(f"Invalid date format: '{value}'") from second_error
        return _ensure_utc(parsed_iso)


def format_datetime_string(value: Union[str, datetime]) -> str:
    """Format a datetime (or parseable string) into the shared display/storage form."""
    if isinstance(value, str):
        dt = parse_datetime_string(value)
    else:
        dt = value
    dt_utc = _ensure_utc(dt)
    return dt_utc.strftime(_PY_FORMAT)


def coerce_datetime(value: Union[str, datetime]) -> datetime:
    """Convert a datetime or compatible string into a UTC-normalized datetime object."""
    if isinstance(value, datetime):
        return _ensure_utc(value)
    return parse_datetime_string(value)
