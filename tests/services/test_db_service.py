"""CRUD coverage for ``services.db_service``."""

from datetime import datetime, timezone

import pytest

from services import db_service


def _iso(dt: datetime) -> str:
	"""Format datetimes to the ISO-like strings stored in the DB."""
	return dt.strftime("%Y-%m-%dT%H:%M:%S")


@pytest.mark.anyio
async def test_download_configuration_crud(db_session):
	"""Create, fetch, list, and delete download configurations."""
	from_date = _iso(datetime(2023, 1, 1, tzinfo=timezone.utc))
	to_date = _iso(datetime(2023, 6, 1, tzinfo=timezone.utc))

	created = await db_service.add_download_configuration(
		session=db_session,
		name="cfg-1",
		source="Binance",
		symbol="BTC/USDT",
		timeframe="1h",
		from_date=from_date,
		to_date=to_date,
		asset_type="crypto",
	)

	assert created.id is not None
	fetched = await db_service.get_download_configuration_by_name(db_session, "cfg-1")
	assert fetched is not None and fetched.id == created.id

	configs = await db_service.get_all_download_configurations(db_session)
	assert len(configs) == 1
	assert configs[0].name == "cfg-1"

	deleted = await db_service.delete_download_configurations(db_session, [created.id])
	assert deleted == 1
	assert await db_service.get_all_download_configurations(db_session) == []


@pytest.mark.anyio
async def test_downloaded_data_crud(db_session):
	"""Validate CRUD operations for the ``DownloadedData`` table."""
	from_date = _iso(datetime(2022, 1, 1, tzinfo=timezone.utc))
	to_date = _iso(datetime(2022, 1, 10, tzinfo=timezone.utc))

	row = await db_service.add_downloaded_data(
		session=db_session,
		symbol="ETH/USDT",
		source="Binance",
		timeframe="1d",
		from_date=from_date,
		to_date=to_date,
		asset_type="crypto",
	)

	rows = await db_service.get_all_downloaded_data(db_session)
	assert len(rows) == 1 and rows[0].id == row.id

	fetched = await db_service.get_downloaded_data_by_ids(db_session, [row.id])
	assert len(fetched) == 1 and fetched[0].symbol == "ETH/USDT"

	deleted = await db_service.delete_downloaded_data(db_session, [row.id])
	assert deleted == 1
	assert await db_service.get_all_downloaded_data(db_session) == []


@pytest.mark.anyio
async def test_backtest_configuration_and_results(db_session):
	"""Exercise config/result persistence for backtests."""
	from_date = _iso(datetime(2021, 7, 1, tzinfo=timezone.utc))
	to_date = _iso(datetime(2021, 12, 1, tzinfo=timezone.utc))
	params = {"window": 14}

	config = await db_service.add_backtest_configuration(
		session=db_session,
		name="bt-1",
		source="Binance",
		symbol="BTC/USDT",
		timeframe="4h",
		from_date=from_date,
		to_date=to_date,
		strategy="sma",
		strat_params=params,
		asset_type="crypto",
	)

	configs = await db_service.get_all_backtest_configurations(db_session)
	assert len(configs) == 1 and configs[0].name == "bt-1"

	result = await db_service.add_backtest_result(
		session=db_session,
		name="bt-1",
		source="Binance",
		symbol="BTC/USDT",
		timeframe="4h",
		from_date=from_date,
		to_date=to_date,
		strategy="sma",
		strat_params=params,
		results_json={"sharpe": 1.2},
		asset_type="crypto",
		return_value=2.5,
		cagr=1.5,
		sharpe_ratio=0.75,
		max_drawdown=-10.0,
		number_of_trades=12,
		winrate=55.0,
		profit_factor=1.4,
		plot="<html></html>",
	)

	assert result.id is not None
	results = await db_service.get_all_backtest_results(db_session)
	assert len(results) == 1
	first = results[0]
	assert first.results_json == {"sharpe": 1.2}
	assert first.return_value == 2.5
	assert first.number_of_trades == 12
	assert first.plot == "<html></html>"

	filtered = await db_service.search_backtest_results(
		session=db_session,
		symbols=["BTC/USDT"],
		strategies=["sma"],
		timeframes=["4h"],
	)
	assert len(filtered) == 1

	deleted = await db_service.delete_backtest_results(db_session, [first.id])
	assert deleted == 1
	assert await db_service.search_backtest_results(db_session, symbols=["BTC/USDT"]) == []
