"""Unit tests for helper utilities in services.backtest_service."""

from datetime import datetime

import numpy as np
import pandas as pd
import polars as pl
import pytest

from services import backtest_service


def test_prepare_pandas_dataset_returns_datetime_index():
    """Polars data should become a pandas table with datetime index."""
    df = pl.DataFrame(
        {
            "timestamp": ["2025-01-01 00:00:00", "2025-01-01 00:01:00"],
            "open": [1, 2],
            "high": [2, 3],
            "low": [0.5, 1.5],
            "close": [1.5, 2.5],
            "volume": [10, 20],
        }
    )

    result = backtest_service._prepare_pandas_dataset(df)

    assert list(result.columns) == ["Open", "High", "Low", "Close", "Volume"]
    assert isinstance(result.index, pd.DatetimeIndex)
    assert result.index.tz is None
    assert result.iloc[0]["Open"] == 1


def test_simple_moving_average_matches_pandas():
    """The custom SMA helper should align with pandas' rolling mean."""
    values = [1, 2, 3, 4, 5]
    window = 3

    expected = pd.Series(values).rolling(window=window, min_periods=window).mean().to_numpy()
    actual = backtest_service.simple_moving_average(values, window)

    np.testing.assert_allclose(actual, expected)


def test_simple_moving_average_requires_full_window():
    """Window sizes larger than the series should yield NaNs."""
    values = [1, 2]
    window = 3

    result = backtest_service.simple_moving_average(values, window)
    assert np.isnan(result[0]) and np.isnan(result[1])


def test_strategy_registry_error_for_unknown():
    """Unknown strategies should raise the registry error."""
    with pytest.raises(backtest_service.StrategyRegistryError):
        backtest_service._require_strategy("Unknown Strategy")


def test_strategy_registry_returns_strategy_class():
    """Valid strategy names should resolve to Strategy subclasses."""
    strategy_cls = backtest_service._require_strategy("SMA strategy")
    assert issubclass(strategy_cls, backtest_service.Strategy)


def test_describe_dataset_gap_none_when_coverage_complete():
    """Helper should return None when dataset spans requested range."""
    df = pl.DataFrame(
        {
            "timestamp": [datetime(2025, 1, 5), datetime(2025, 1, 25)],
            "open": [1, 2],
            "high": [2, 3],
            "low": [0.5, 1.5],
            "close": [1.5, 2.5],
            "volume": [10, 20],
        }
    )
    gap = backtest_service._describe_dataset_gap(
        df,
        datetime(2025, 1, 5),
        datetime(2025, 1, 25),
    )
    assert gap is None


def test_describe_dataset_gap_reports_missing_tail():
    """Helper should flag when dataset ends before requested end date."""
    df = pl.DataFrame(
        {
            "timestamp": [datetime(2025, 1, 5), datetime(2025, 1, 20)],
            "open": [1, 2],
            "high": [2, 3],
            "low": [0.5, 1.5],
            "close": [1.5, 2.5],
            "volume": [10, 20],
        }
    )
    gap = backtest_service._describe_dataset_gap(
        df,
        datetime(2025, 1, 5),
        datetime(2025, 1, 25),
    )
    assert gap is not None
    assert "ends at" in gap


def test_describe_dataset_gap_reports_missing_head():
    """Helper should flag when dataset starts after requested start date."""
    df = pl.DataFrame(
        {
            "timestamp": [datetime(2025, 1, 10), datetime(2025, 1, 20)],
            "open": [1, 2],
            "high": [2, 3],
            "low": [0.5, 1.5],
            "close": [1.5, 2.5],
            "volume": [10, 20],
        }
    )
    gap = backtest_service._describe_dataset_gap(
        df,
        datetime(2025, 1, 5),
        datetime(2025, 1, 25),
    )
    assert gap is not None
    assert "starts at" in gap
