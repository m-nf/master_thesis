"""Integration tests for CCXT download workflow."""

from __future__ import annotations

from collections import deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List

from data_store.data_store import ParquetDataStore
import pytest

import config
import data_store as parquet_module
from services import db_service, download_service


class RecorderExchange:
	"""CCXT-like exchange stub that records `fetchOHLCV` invocations."""

	instances: list["RecorderExchange"] = []
	_batches_template: List[List[List[float]]] = []
	_symbol: str = ""

	@classmethod
	def configure(cls, *, batches: List[List[List[float]]], symbol: str) -> None:
		"""Prime the class-level batch templates and clear prior instances."""
		cls._batches_template = [[list(row) for row in batch] for batch in batches]
		cls._symbol = symbol
		cls.instances = []

	def __init__(self) -> None:
		self.enableRateLimit = True
		self._batches = deque([[list(row) for row in batch] for batch in self._batches_template])
		self.calls: list[dict] = []
		self.markets: dict[str, dict] = {}
		RecorderExchange.instances.append(self)

	async def load_markets(self) -> None:
		"""Mimic ``ccxt`` behavior by exposing the configured symbol."""
		self.markets = {self._symbol: {}}

	async def fetchOHLCV(
		self,
		symbol: str,
		timeframe: str,
		*,
		since: int | None = None,
		limit: int | None = None,
		params: dict | None = None,
	) -> list[list[float]]:
		self.calls.append(
			{"symbol": symbol, "timeframe": timeframe, "since": since, "limit": limit, "params": params}
		)
		if self._batches:
			return self._batches.popleft()
		return []

	async def close(self) -> None:
		"""Satisfy the ``ccxt`` exchange interface without cleanup."""
		return None


class _TempSettings:
	"""Minimal settings stub exposing only ``data_folder_path``."""

	def __init__(self, data_folder_path: Path) -> None:
		self.data_folder_path = str(data_folder_path)


def _override_data_folder(monkeypatch: pytest.MonkeyPatch, base_dir: Path) -> None:
	"""Point both config modules to a temporary data directory."""
	settings = _TempSettings(base_dir)

	def _get_settings() -> _TempSettings:
		return settings

	monkeypatch.setattr(config, "get_settings", _get_settings)
	monkeypatch.setattr(parquet_module.config, "get_settings", _get_settings)


def _install_ccxt_stub(
	monkeypatch: pytest.MonkeyPatch,
	*,
	batches: List[List[List[float]]],
	symbol: str,
) -> type[RecorderExchange]:
	"""Inject ``RecorderExchange`` into download_service for deterministic runs."""
	RecorderExchange.configure(batches=batches, symbol=symbol)
	monkeypatch.setattr(download_service.ccxt, "binance", RecorderExchange)
	return RecorderExchange


def _build_batches(start: datetime, count: int) -> List[List[list[float]]]:
	"""Create OHLCV batches spanning consecutive minutes for tests."""
	rows: list[list[float]] = []
	for idx in range(count):
		ts = int((start + timedelta(minutes=idx)).timestamp() * 1000)
		price = float(idx + 1)
		rows.append([ts, price, price + 1, price - 1, price + 0.5, price * 10])
	midpoint = count // 2
	return [rows[:midpoint], rows[midpoint:]]


@pytest.mark.anyio("asyncio")
async def test_handle_data_download_persists_parquet_and_metadata(
	monkeypatch,
	db_session,
	parquet_dir,
	task_manager_stub,
):
	"""Full download flow should persist Parquet files and metadata rows."""
	symbol = "BTC/USDT"
	timeframe = "1m"
	start = datetime(2021, 1, 1, tzinfo=timezone.utc)
	end = start + timedelta(minutes=5)

	_override_data_folder(monkeypatch, parquet_dir)
	batches = _build_batches(start, count=6)
	recorder_cls = _install_ccxt_stub(monkeypatch, batches=batches, symbol=symbol)

	result = await download_service.handle_data_download(
		session=db_session,
		source="Binance",
		symbols=[symbol],
		timeframes=[timeframe],
		from_date=start,
		to_date=end,
		task_id="job-1",
	)

	assert result["summary"]["total_rows"] == 6
	assert len(result["items"]) == 1
	item = result["items"][0]
	assert item["row_count"] == 6
	dataset_path = Path(item["file_path"])
	assert dataset_path.exists()
	df = ParquetDataStore.read_file(dataset_path)
	assert df.height == 6
	records = await db_service.get_all_downloaded_data(db_session)
	assert len(records) == 1
	assert records[0].symbol == symbol
	assert any(
		update.message and "Persisted" in update.message
		for update in task_manager_stub.updates
	)
	assert recorder_cls.instances and recorder_cls.instances[0]._batches == deque()


@pytest.mark.anyio("asyncio")
async def test_handle_data_download_honors_ccxt_limit(monkeypatch, db_session, parquet_dir):
	"""Custom CCXT limits should propagate to the stubbed exchange calls."""
	symbol = "BTC/USDT"
	timeframe = "1m"
	start = datetime(2021, 2, 1, tzinfo=timezone.utc)
	end = start + timedelta(minutes=4)

	_override_data_folder(monkeypatch, parquet_dir)
	batches = _build_batches(start, count=5)
	recorder_cls = _install_ccxt_stub(monkeypatch, batches=batches, symbol=symbol)
	monkeypatch.setitem(download_service.constants.CCXT_LIMITS, "binance", 2)

	result = await download_service.handle_data_download(
		session=db_session,
		source="Binance",
		symbols=[symbol],
		timeframes=[timeframe],
		from_date=start,
		to_date=end,
	)

	assert result["summary"]["total_rows"] == 5
	assert len(recorder_cls.instances) == 1
	calls = recorder_cls.instances[0].calls
	assert len(calls) >= 2
	assert all(call["limit"] <= 2 for call in calls)
	assert calls[0]["since"] == int(start.timestamp() * 1000)
	assert all(call.get("params") == {} for call in calls)
