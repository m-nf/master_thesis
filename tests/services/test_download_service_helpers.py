"""Unit tests for helper functions in services.download_service."""

import pytest

from services import download_service


def test_resolve_ccxt_limit_with_int():
    """Ensure exchanges with integer limits are returned verbatim."""
    assert download_service._resolve_ccxt_limit("binance") == 1000


def test_resolve_ccxt_limit_with_tuple():
    """Ensure tuple-based rate limits use the first element."""
    assert download_service._resolve_ccxt_limit("coinbase") == 300


def test_resolve_ccxt_limit_missing_returns_none():
    """Unknown exchanges should yield ``None`` for the rate limit."""
    assert download_service._resolve_ccxt_limit("nonexistent") is None


def test_resolve_ccxt_limit_bitget_history_cap():
    """Bitget historical endpoint may only return 200 candles per request."""
    assert download_service._resolve_ccxt_limit("bitget") == 200


def test_estimate_candles_remaining_basic():
    """Compute the number of candles remaining when target is ahead."""
    timeframe_ms = 60_000
    current = 0
    until = 60_000 * 5

    assert download_service._estimate_candles_remaining(current, until, timeframe_ms) == 6


def test_estimate_candles_remaining_zero_when_past_unix():
    """Return zero when the target time precedes the current timestamp."""
    timeframe_ms = 60_000
    current = 100
    until = 0

    assert download_service._estimate_candles_remaining(current, until, timeframe_ms) == 0
