"""Download service orchestrating data source fetches and persistence."""

from __future__ import annotations

import asyncio
import importlib
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
import math
from pathlib import Path
from typing import Any, Optional, Sequence, cast

import ccxt.async_support as ccxt
import dukascopy_python as dukascopy
import investpy
import numpy as np
import pandas as pd
import polars as pl
from sqlalchemy.ext.asyncio import AsyncSession

import constants
from services import db_service
from utils.datetime_utils import format_datetime_string


TIMEFRAME_TO_MS: dict[str, int] = {
	"1s": 1_000,
	"10s": 10_000,
	"30s": 30_000,
	"1m": 60_000,
	"3m": 180_000,
	"5m": 300_000,
	"10m": 600_000,
	"15m": 900_000,
	"30m": 1_800_000,
	"1h": 3_600_000,
	"2h": 7_200_000,
	"4h": 14_400_000,
	"6h": 21_600_000,
	"8h": 28_800_000,
	"12h": 43_200_000,
	"1d": 86_400_000,
	"3d": 259_200_000,
	"1W": 604_800_000,
	"1w": 604_800_000,
	"1M": 2_592_000_000,
}

_OHLCV_COLUMNS = ["open", "high", "low", "close", "volume"]


def _to_iso(value: Optional[object]) -> Optional[str]:
	"""Convert timestamps to the shared UTC datetime string."""

	if value is None:
		return None
	if isinstance(value, pd.Timestamp):
		return format_datetime_string(value.to_pydatetime())
	if isinstance(value, datetime):
		return format_datetime_string(value)
	if isinstance(value, str):
		try:
			return format_datetime_string(value)
		except ValueError:
			return value
	if isinstance(value, (int, float)):
		try:
			seconds = value / 1000 if abs(value) >= 1_000_000_000_000 else value
			return format_datetime_string(datetime.fromtimestamp(seconds, tz=timezone.utc))
		except Exception:
			return str(value)
	return str(value)


def _as_utc_timestamp(value: datetime | pd.Timestamp) -> pd.Timestamp:
	"""Return a pandas UTC timestamp from any datetime-like input."""

	ts = pd.Timestamp(value)
	if ts.tzinfo is None or ts.tz is None:
		return ts.tz_localize("UTC")
	return ts.tz_convert("UTC")


def timeframe_to_ms(timeframe: str) -> int:
	"""Return the duration of ``timeframe`` expressed in milliseconds.

	Args:
		timeframe: Interval string such as ``1m`` or ``4h``.

	Returns:
		int: Number of milliseconds represented by the interval.

	Raises:
		ValueError: If the timeframe string is not present in ``TIMEFRAME_TO_MS``.
	"""
	if timeframe not in TIMEFRAME_TO_MS:
		raise ValueError(f"Unsupported timeframe '{timeframe}'")
	return TIMEFRAME_TO_MS[timeframe]


def timeframe_to_timedelta(timeframe: str) -> timedelta:
	"""Convert timeframe strings (``1m``, ``4h``) into ``timedelta`` objects.

	Args:
		timeframe: Interval string supported by download sources.

	Returns:
		timedelta: Approximate duration represented by the interval.

	Raises:
		ValueError: If the string cannot be parsed or uses unsupported units.
	"""
	unit = timeframe[-1]
	quantity = timeframe[:-1]
	if not quantity.isdigit():
		raise ValueError(f"Unsupported timeframe '{timeframe}' for timedelta conversion")
	value = int(quantity)
	if unit == "s":
		return timedelta(seconds=value)
	if unit == "m":
		return timedelta(minutes=value)
	if unit == "h":
		return timedelta(hours=value)
	if unit in {"d", "D"}:
		return timedelta(days=value)
	if unit in {"w", "W"}:
		return timedelta(weeks=value)
	if unit == "M":
		# Approximate month length at 30 days; acceptable for progress estimation.
		return timedelta(days=30 * value)
	raise ValueError(f"Unsupported timeframe '{timeframe}' for timedelta conversion")


def calculate_expected_candles(from_date: datetime, to_date: datetime, timeframe: str) -> int:
	"""Estimate the number of rows a download should produce.

	Args:
		from_date: Inclusive UTC start timestamp.
		to_date: Exclusive UTC end timestamp.
		timeframe: Interval string (``1m``, ``1h``, etc.).

	Returns:
		int: Estimated OHLCV candle count assuming continuous trading.

	Notes:
		``to_date`` is treated as an exclusive bound; candles stamped exactly at
		that timestamp are not counted. Actual exchanges may observe trading halts
		or limited sessions, so fewer rows might be persisted in practice.
	"""

	if to_date <= from_date:
		return 0
	try:
		interval_ms = timeframe_to_ms(timeframe)
	except ValueError:
		return 0
	span_ms = (to_date - from_date).total_seconds() * 1000
	if span_ms <= 0:
		return 0
	return int(math.ceil(span_ms / interval_ms))


class DataSource(ABC):
	"""Abstract base for all download providers."""

	def __init__(
		self,
		displayed_source: str,
		internal_source: str,
		symbol: str,
		timeframe: str,
		from_date: datetime,
		to_date: datetime,
		asset_type: Optional[str] = None,
	) -> None:
		self.displayed_source: str = displayed_source
		self.internal_source: str = internal_source
		self.symbol: str = symbol
		self.timeframe: str = timeframe
		self.from_date: datetime = from_date
		self.to_date: datetime = to_date
		self.asset_type: Optional[str] = asset_type
		self.source_name: str = displayed_source  # backwards compatibility for callers
		self._task_mgr: Optional[Any] = None
		self._task_id: Optional[str] = None
		self._dataset_path: Optional[Path] = None
		self._chunk_files: list[Path] = []
		self._rows_persisted: int = 0
		self._batches_completed: int = 0
		self._first_timestamp: Optional[datetime] = None
		self._last_timestamp: Optional[datetime] = None
		self.create_internal_variables()

	def create_internal_variables(self) -> None:
		"""Hook for subclasses to prepare provider specific cached values."""

	def _emit_progress(
		self,
		message: str,
		*,
		rows: Optional[int] = None,
		batches: Optional[int] = None,
	) -> None:
		"""Propagate task progress to ``task_manager`` if tracking is enabled."""
		if self._task_mgr and self._task_id:
			rows_value = rows if rows is not None else self._rows_persisted
			batches_value = batches if batches is not None else self._batches_completed
			self._task_mgr.update_progress(
				self._task_id,
				progress_message=message,
				rows_fetched=rows_value,
				batches_completed=batches_value,
			)

	@abstractmethod
	async def fetch_ohlcv(self) -> int:
		"""Fetch OHLCV data and persist chunks via ``_write_chunk``.

		Returns the total number of rows written.
		"""

	@abstractmethod
	def prep_downloaded_data(self, df_pd: pd.DataFrame) -> pl.DataFrame:
		"""Allow subclasses to normalize data just before persistence."""

	def _start_stream(self, destination: Path) -> None:
		"""Prepare internal state for streaming Parquet writes."""

		if destination.exists():
			destination.unlink()
		self._dataset_path = destination
		self._chunk_files = []
		self._rows_persisted = 0
		self._batches_completed = 0
		self._first_timestamp = None
		self._last_timestamp = None

	@staticmethod
	def _coerce_to_datetime(value: Any) -> Optional[datetime]:
		"""Convert arrow/pandas timestamp variants into naive UTC datetimes."""
		try:
			ts = pd.Timestamp(value)  # type: ignore[arg-type]
		except Exception:
			return None
		if pd.isna(ts):
			return None
		ts_utc = _as_utc_timestamp(ts)
		return ts_utc.to_pydatetime()

	def _write_chunk(self, chunk_pd: pd.DataFrame) -> int:
		"""Convert a pandas chunk to Polars, filter duplicates, and append to Parquet."""

		if chunk_pd is None or chunk_pd.empty:
			return 0
		processed = self.prep_downloaded_data(chunk_pd)
		if processed is None or processed.height == 0:
			return 0
		if "timestamp" in processed.columns:
			processed = processed.sort("timestamp")
			if self._last_timestamp is not None:
				processed = processed.filter(pl.col("timestamp") > pl.lit(self._last_timestamp))
			if processed.height == 0:
				return 0
			series = processed.get_column("timestamp")
			ts_min = self._coerce_to_datetime(series.min())
			ts_max = self._coerce_to_datetime(series.max())
			if ts_min is not None and (self._first_timestamp is None or ts_min < self._first_timestamp):
				self._first_timestamp = ts_min
			if ts_max is not None and (self._last_timestamp is None or ts_max > self._last_timestamp):
				self._last_timestamp = ts_max

		if self._dataset_path is None:
			raise RuntimeError("Stream destination not initialized.")
		chunk_index = len(self._chunk_files)
		chunk_name = f"{self._dataset_path.stem}_chunk{chunk_index}{self._dataset_path.suffix}"
		chunk_path = self._dataset_path.with_name(chunk_name)
		if chunk_path.exists():
			chunk_path.unlink()
		processed.write_parquet(
			chunk_path,
			compression="zstd",
			use_pyarrow=False,
		)
		self._chunk_files.append(chunk_path)
		self._rows_persisted += processed.height
		self._batches_completed += 1
		return processed.height

	def _finalize_stream(self, remove_file: bool) -> None:
		"""Finalize Parquet chunks and optionally delete the destination file."""

		chunk_files = self._chunk_files
		self._chunk_files = []
		path = self._dataset_path
		self._dataset_path = None
		if remove_file:
			for chunk in chunk_files:
				chunk.unlink(missing_ok=True)
			if path and path.exists():
				path.unlink(missing_ok=True)
			return
		if not chunk_files or path is None:
			for chunk in chunk_files:
				chunk.unlink(missing_ok=True)
			return
		if len(chunk_files) == 1:
			chunk_files[0].replace(path)
		else:
			lazy_frames = [pl.scan_parquet(chunk) for chunk in chunk_files]
			try:
				pl.concat(lazy_frames, how="vertical_relaxed").sink_parquet(
					path,
					compression="zstd",
				)
			finally:
				for chunk in chunk_files:
					chunk.unlink(missing_ok=True)

	async def download_and_store(
		self,
		session: AsyncSession,
		task_id: Optional[str] = None,
		**_: object,
	) -> dict:
		"""Execute the full download pipeline for a single symbol/timeframe pair.

		The method buffers Parquet-ready chunks from the concrete ``DataSource`` via
		:meth:`fetch_ohlcv`, emits progress updates, and finally records the resulting
		dataset in both the filesystem and database. All steps are transactional: a
		failure clears any partially assembled Parquet data and
		surfaces a descriptive error so the GUI can report what went wrong.

		Args:
			session: Async SQLAlchemy session used to persist downloaded-data metadata.
			task_id: Optional ``task_manager`` identifier for progress updates.
			**_: Provider-specific keyword arguments (unused by the base implementation).

		Returns:
			dict: File path, metadata ID, normalized timestamps, and written row count.

		Raises:
			ValueError: If no rows were fetched for the requested range.
			RuntimeError: If the provider raised a non-validation error during download.

		Notes:
			This routine handles bookkeeping common to every provider (path construction,
			Parquet data store interactions, metadata persistence) so subclasses only focus on
			streaming data through ``_write_chunk``.
		"""

		symbol = self.symbol
		from_date = self.from_date
		to_date = self.to_date

		task_mgr = None
		if task_id:
			from services.task_manager import task_manager  # local import avoids cycle

			task_mgr = task_manager
			task_mgr.update_progress(task_id, progress_message=f"Fetching data for {symbol}...")

		from data_store.data_store import ParquetDataStore

		from_date_str = format_datetime_string(self.from_date)
		to_date_str = format_datetime_string(self.to_date)
		file_path = ParquetDataStore.build_data_path(
			source=self.internal_source,
			symbol=self.symbol,
			timeframe=self.timeframe,
			from_date=from_date_str,
			to_date=to_date_str,
			asset_type=self.asset_type,
		)
		file_path.parent.mkdir(parents=True, exist_ok=True)
		self._start_stream(file_path)

		self._task_mgr = task_mgr
		self._task_id = task_id
		try:
			await self.fetch_ohlcv()
		except Exception as exc:
			self._finalize_stream(remove_file=True)
			self._task_mgr = None
			self._task_id = None
			if isinstance(exc, ValueError):
				raise
			raise RuntimeError(
				f"{self.symbol}-{self.timeframe} download failed: {exc}"
			) from exc
		finally:
			self._task_mgr = None
			self._task_id = None
		rows_written = self._rows_persisted
		if rows_written <= 0:
			self._finalize_stream(remove_file=True)
			raise ValueError(
				f"No data available for {symbol} from {self.displayed_source} in the given range."
			)

		self._finalize_stream(remove_file=False)

		if task_mgr and task_id:
			task_mgr.update_progress(
				task_id,
				progress_message=f"Persisted {rows_written} rows, storing metadata...",
			)

		if task_mgr and task_id:
			task_mgr.update_progress(task_id, progress_message="Saving metadata to database...")

		metadata = await db_service.add_downloaded_data(
			session=session,
			symbol=self.symbol,
			source=self.displayed_source,
			timeframe=self.timeframe,
			from_date=from_date_str,
			to_date=to_date_str,
			asset_type=self.asset_type,
		)

		if task_mgr and task_id:
			task_mgr.update_progress(task_id, progress_message="Finalizing...")

		start_ts = _to_iso(self._first_timestamp)
		end_ts = _to_iso(self._last_timestamp)

		return {
			"metadata_id": metadata.id,
			"file_path": str(file_path),
			"row_count": rows_written,
			"from_date": start_ts,
			"to_date": end_ts,
			"source": self.displayed_source,
			"symbol": self.symbol,
			"timeframe": self.timeframe,
		}


def _normalize_pandas_for_polars(
	df_pd: pd.DataFrame,
	*,
	timestamp_column: Optional[str] = None,
	numeric_columns: Sequence[str] = (),
) -> pd.DataFrame:
	"""Coerce pandas dtypes to NumPy-backed types before converting to Polars."""
	if df_pd.empty:
		return df_pd

	df_pd = df_pd.convert_dtypes(dtype_backend="numpy_nullable")

	if timestamp_column and timestamp_column in df_pd.columns:
		timestamps = pd.to_datetime(
			df_pd[timestamp_column],
			utc=True,
			errors="coerce",
		)
		timestamps = timestamps.dt.tz_convert(None)
		df_pd[timestamp_column] = timestamps.astype("datetime64[ns]")
		df_pd.dropna(subset=[timestamp_column], inplace=True)

	for column in numeric_columns:
		if column in df_pd.columns:
			df_pd[column] = df_pd[column].astype(np.float64, copy=False)

	return df_pd


def _resolve_ccxt_limit(exchange_name: str) -> Optional[int]:
	"""Return the per-request candle limit for a CCXT exchange."""
	limit_hint = constants.CCXT_LIMITS.get(exchange_name)
	if isinstance(limit_hint, int):
		return limit_hint if limit_hint > 0 else None
	if isinstance(limit_hint, (tuple, list)) and limit_hint:
		primary = limit_hint[0]
		if isinstance(primary, int) and primary > 0:
			return primary
	return None


def _estimate_candles_remaining(current_ts: int, until_ts: int, timeframe_ms: int) -> int:
	"""Return an upper bound on how many candles remain in a download loop."""
	if current_ts >= until_ts or timeframe_ms <= 0:
		return 0
	remaining_span = until_ts - current_ts
	return max(0, int(math.ceil(remaining_span / timeframe_ms)))


class CCXTExchange(DataSource):
	"""Data source implementation for CCXT supported exchanges."""

	def __init__(
		self,
		displayed_source: str,
		internal_source: str,
		symbol: str,
		timeframe: str,
		from_date: datetime,
		to_date: datetime,
		asset_type: Optional[str] = None,
	) -> None:
		self._exchange_instance: Optional[ccxt.Exchange] = None
		self.exchange_class: type[ccxt.Exchange]
		super().__init__(
			displayed_source=displayed_source,
			internal_source=internal_source,
			symbol=symbol,
			timeframe=timeframe,
			from_date=from_date,
			to_date=to_date,
			asset_type=asset_type,
		)

	def create_internal_variables(self) -> None:
		if not hasattr(ccxt, self.internal_source):
			raise ValueError(
				f"Exchange '{self.internal_source}' not supported. Available sources: '{constants.DATA_SOURCES}'."
			)
		self.exchange_class = getattr(ccxt, self.internal_source)

	async def _get_exchange(self) -> ccxt.Exchange:
		if self._exchange_instance is None:
			instance = self.exchange_class()
			instance.enableRateLimit = True  # type: ignore[attr-defined]
			self._exchange_instance = instance
		return self._exchange_instance

	async def close(self) -> None:
		if self._exchange_instance is not None:
			await self._exchange_instance.close()
			self._exchange_instance = None

	async def fetch_ohlcv(self) -> int:
		"""Stream candles from a CCXT exchange, writing them incrementally to Parquet chunks.

		The method pages through exchange history using CCXT's ``fetchOHLCV`` API,
		respecting per-exchange limits and using ``since``/``until`` parameters when
		available. Each batch is converted to pandas, deduplicated, and forwarded to
		``_write_chunk`` so massive downloads never require holding all rows in memory.
		Progress updates estimate completion by comparing persisted rows to the expected
		candle count.

		Returns:
			int: Number of rows successfully written for this symbol/timeframe.

		Raises:
			ValueError: If the symbol or timeframe is not supported by the exchange.
		"""
		exchange = await self._get_exchange()
		await exchange.load_markets()

		if not await self.validate_symbol(self.symbol):
			raise ValueError(
				f"Symbol '{self.symbol}' not available on {self.displayed_source}. Use format like 'BTC/USDT'."
			)

		since_ms = int(self.from_date.timestamp() * 1000)
		until_ms = int(self.to_date.timestamp() * 1000)
		try:
			timeframe_ms = timeframe_to_ms(self.timeframe)
		except ValueError as exc:
			raise ValueError(f"Unsupported timeframe '{self.timeframe}' for CCXT exchange") from exc

		expected_total = calculate_expected_candles(self.from_date, self.to_date, self.timeframe)
		limit = _resolve_ccxt_limit(self.internal_source)

		total_rows = 0
		current_since = since_ms
		skip_until = self.internal_source in getattr(constants, "CCXT_SKIP_UNTIL_PARAM", set())
		empty_responses = 0
		use_until_param = not skip_until and limit is None

		while current_since < until_ms:
			params = {"until": until_ms} if use_until_param else {}
			batch_limit = limit
			if batch_limit is None:
				remaining = _estimate_candles_remaining(current_since, until_ms, timeframe_ms)
				batch_limit = min(remaining, 1000)
			batch = await exchange.fetchOHLCV(  # type: ignore[attr-defined]
				self.symbol,
				self.timeframe,
				since=current_since,
				limit=batch_limit,
				params=params,
			)
			if not batch:
				empty_responses += 1
				if empty_responses >= 20:
					break
				current_since += timeframe_ms
				await asyncio.sleep(0.5)
				continue
			empty_responses = 0
			chunk = pd.DataFrame(batch, columns=["timestamp", "open", "high", "low", "close", "volume"])
			chunk["timestamp"] = pd.to_datetime(chunk["timestamp"], unit="ms", utc=True)
			chunk.drop_duplicates(subset="timestamp", keep="last", inplace=True)
			chunk.sort_values("timestamp", inplace=True)
			rows = self._write_chunk(chunk)
			total_rows += rows

			if expected_total > 0:
				progress = min(100.0, (self._rows_persisted / expected_total) * 100)
				self._emit_progress(
					f"{self.displayed_source} download: {progress:.1f}% "
					f"({self._rows_persisted}/{expected_total} rows)"
				)
			else:
				self._emit_progress(
					f"{self.displayed_source} download: {self._rows_persisted} rows"
				)

			last_batch_ts = batch[-1][0]
			if last_batch_ts >= until_ms:
				break
			if last_batch_ts <= current_since:
				current_since += timeframe_ms
			else:
				current_since = last_batch_ts + timeframe_ms
			await asyncio.sleep(0.5)

		return total_rows


	def prep_downloaded_data(self, df_pd: pd.DataFrame) -> pl.DataFrame:
		"""Normalize CCXT OHLCV columns and clamp to the requested time window."""
		# CCXT schema: index, timestamp, open, high, low, close, volume
		df_pd = df_pd.copy()
		df_pd = _normalize_pandas_for_polars(
			df_pd,
			timestamp_column="timestamp",
			numeric_columns=_OHLCV_COLUMNS,
		)
		df = pl.from_pandas(df_pd, include_index=False)
		if "timestamp" in df.columns:
			df = df.with_columns(
				pl.col("timestamp")
				.cast(pl.Datetime("ms"))
				.dt.replace_time_zone("UTC")
			)
		lower_bound = _as_utc_timestamp(pd.Timestamp(self.from_date)).to_pydatetime()
		upper_bound = _as_utc_timestamp(pd.Timestamp(self.to_date)).to_pydatetime()
		df = df.filter(
			(pl.col("timestamp") >= pl.lit(lower_bound)) &
			(pl.col("timestamp") < pl.lit(upper_bound))
		)
		return df.with_columns(
			pl.col("open").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("high").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("low").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("close").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("volume").cast(pl.Decimal(precision=38, scale=6)),
		)


	async def validate_symbol(self, symbol: str) -> bool:
		"""Return True if the exchange lists the requested symbol."""
		try:
			exchange = await self._get_exchange()
			await exchange.load_markets()
			markets = getattr(exchange, "markets", None)
			return bool(markets and symbol in markets)  # type: ignore[operator]
		except Exception:
			return False

class InvestingComSource(DataSource):
	"""Investing.com provider backed by investpy."""

	def __init__(
		self,
		displayed_source: str,
		internal_source: str,
		symbol: str,
		timeframe: str,
		from_date: datetime,
		to_date: datetime,
		asset_type: Optional[str] = None,
	) -> None:
		self._investpy_product: str
		self._investpy_module: str
		self._investpy_function: str
		self._investpy_arg_names: Sequence[str]
		self._investpy_interval: str
		super().__init__(
			displayed_source=displayed_source,
			internal_source=internal_source,
			symbol=symbol,
			timeframe=timeframe,
			from_date=from_date,
			to_date=to_date,
			asset_type=asset_type,
		)

	def create_internal_variables(self) -> None:
		if self.asset_type is None:
			raise ValueError("asset_type is required for Investing.com data source")
		if self.asset_type not in constants.INVESTPY_ASSETS_MAP:
			raise ValueError(f"Asset type '{self.asset_type}' not supported by Investing.com")
		if self.timeframe not in constants.INVESTPY_SUPPORTED_TIMEFRAMES:
			raise ValueError(f"Timeframe '{self.timeframe}' not supported by Investing.com")

		product, module_name, func_name, arg_names = constants.INVESTPY_ASSETS_MAP[self.asset_type]
		self._investpy_product = product
		self._investpy_module = module_name
		self._investpy_function = func_name
		self._investpy_arg_names = tuple(arg_names)
		self._investpy_interval = constants.INVESTPY_SUPPORTED_TIMEFRAMES[self.timeframe]

	async def fetch_ohlcv(self) -> int:
		"""Download Investing.com data in manageable chunks and persist it to Parquet chunks.

		A rolling window iterates across the requested date span, fetching up to 1000
		candles at a time through ``investpy`` search adapters. Each slice is cleaned,
		renamed into the canonical schema, deduplicated, and persisted immediately so the
		process is resilient to partial failures and memory spikes.

		Returns:
			int: Number of rows written for the requested instrument and timeframe.

		Raises:
			ValueError: If the asset type, timeframe, or symbol is unsupported.
		"""
		expected_total = calculate_expected_candles(self.from_date, self.to_date, self.timeframe)
		chunk_size = 1000
		interval_delta = timeframe_to_timedelta(self.timeframe)
		total_rows = 0
		current_start = self.from_date

		while current_start < self.to_date:
			current_end = current_start + interval_delta * (chunk_size - 1)
			if current_end > self.to_date:
				current_end = self.to_date
			pandas_df = await asyncio.to_thread(self._fetch_range_sync, current_start, current_end)
			if pandas_df is None or pandas_df.empty:
				if total_rows == 0:
					break
				current_start = current_end + interval_delta
				await asyncio.sleep(0.5)
				continue

			pandas_df = pandas_df.copy()
			if "Date" in pandas_df.columns:
				pandas_df["Date"] = pd.to_datetime(pandas_df["Date"], utc=True, errors="coerce")
				pandas_df.dropna(subset=["Date"], inplace=True)
				pandas_df.rename(columns={"Date": "timestamp"}, inplace=True)
			else:
				index_name = pandas_df.index.name or "index"
				pandas_df.index = pd.to_datetime(pandas_df.index, utc=True, errors="coerce")
				pandas_df = pandas_df[~pandas_df.index.isna()]
				pandas_df = pandas_df.reset_index().rename(columns={index_name: "timestamp"})

			pandas_df.drop_duplicates(subset="timestamp", keep="last", inplace=True)
			pandas_df.sort_values("timestamp", inplace=True)

			rows = self._write_chunk(pandas_df)
			total_rows += rows

			if expected_total > 0:
				progress = min(100.0, (self._rows_persisted / expected_total) * 100)
				self._emit_progress(
					f"Investing.com download: {progress:.1f}% "
					f"({self._rows_persisted}/{expected_total} rows)"
				)
			else:
				self._emit_progress(
					f"Investing.com download: {self._rows_persisted} rows"
				)

			last_ts_dt = self._coerce_to_datetime(pandas_df["timestamp"].iloc[-1])
			if last_ts_dt is not None:
				next_start = last_ts_dt + interval_delta
			else:
				next_start = current_end + interval_delta
			current_start = max(next_start, current_end + interval_delta)
			if current_start > self.to_date:
				break
			await asyncio.sleep(0.5)

		return total_rows

	def _fetch_range_sync(self, start: datetime, end: datetime) -> pd.DataFrame:
		"""Synchronously fetch a partial Investing.com range using ``investpy`` adapters."""
		module = importlib.import_module(f"investpy.{self._investpy_module}")
		func = getattr(module, self._investpy_function)

		search_obj = cast(
			investpy.search.SearchObj,
			investpy.search.search_quotes(
				text=self.symbol,
				products=[self._investpy_product],
				n_results=1,
			),
		)
		if search_obj is None:
			raise ValueError(
				f"Symbol '{self.symbol}' not found for asset type '{self.asset_type}' on '{self.displayed_source}'"
			)

		kwargs: dict[str, object] = {}
		for arg in self._investpy_arg_names:
			if arg in {"stock", "fund", "etf", "index", "currency_cross", "bond", "commodity", "certificate"}:
				kwargs[arg] = search_obj.symbol
			elif arg == "country":
				kwargs[arg] = search_obj.country

		kwargs["from_date"] = start.strftime("%d/%m/%Y")
		kwargs["to_date"] = end.strftime("%d/%m/%Y")
		kwargs["interval"] = self._investpy_interval

		return cast(pd.DataFrame, func(**kwargs))

	def prep_downloaded_data(self, df_pd: pd.DataFrame) -> pl.DataFrame:
		"""Rename Investing.com columns and convert them to the canonical schema."""
		df_pd = df_pd.copy().reset_index(drop=True)
		rename_map = {
			"Date": "timestamp",
			"Open": "open",
			"High": "high",
			"Low": "low",
			"Close": "close",
			"Volume": "volume",
		}
		available_map = {k: v for k, v in rename_map.items() if k in df_pd.columns}
		if available_map:
			df_pd.rename(columns=available_map, inplace=True)
		if "Currency" in df_pd.columns:
			df_pd.drop(columns=["Currency"], inplace=True)
		df_pd = _normalize_pandas_for_polars(
			df_pd,
			timestamp_column="timestamp",
			numeric_columns=_OHLCV_COLUMNS,
		)
		df = pl.from_pandas(df_pd, include_index=False)
		df = df.with_columns(
			pl.col("timestamp")
			.cast(pl.Datetime("ms"))
			.dt.replace_time_zone("UTC")
		)
		lower_bound = _as_utc_timestamp(pd.Timestamp(self.from_date)).to_pydatetime()
		upper_bound = _as_utc_timestamp(pd.Timestamp(self.to_date)).to_pydatetime()
		df = df.filter(
			(pl.col("timestamp") >= pl.lit(lower_bound)) &
			(pl.col("timestamp") < pl.lit(upper_bound))
		)
		return df.with_columns(
			pl.col("open").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("high").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("low").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("close").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("volume").cast(pl.Decimal(precision=38, scale=6)),
		)

class DukasCopyBank(DataSource):
	"""DukasCopy Bank provider relying on dukascopy-python."""

	def __init__(
		self,
		displayed_source: str,
		internal_source: str,
		symbol: str,
		timeframe: str,
		from_date: datetime,
		to_date: datetime,
		asset_type: Optional[str] = None,
	) -> None:
		self._dukascopy_timeframe: str
		self._dukascopy_price_side: str
		super().__init__(
			displayed_source=displayed_source,
			internal_source=internal_source,
			symbol=symbol,
			timeframe=timeframe,
			from_date=from_date,
			to_date=to_date,
			asset_type=asset_type,
		)

	def create_internal_variables(self) -> None:
		if self.timeframe not in constants.DUKASCOPY_SUPPORTED_TIMEFRAMES:
			raise ValueError(f"Timeframe '{self.timeframe}' not supported by '{self.displayed_source}'")
		if self.asset_type is None or self.asset_type not in constants.DUKASCOPY_ASSETS_TYPES:
			raise ValueError(f"Asset type '{self.asset_type}' not supported by '{self.displayed_source}'")

		self._dukascopy_timeframe = constants.DUKASCOPY_SUPPORTED_TIMEFRAMES[self.timeframe]
		self._dukascopy_price_side = constants.DUKASCOPY_ASSETS_TYPES[self.asset_type]

	async def fetch_ohlcv(self) -> int:
		"""Retrieve DukasCopy candles in large batches and stream them into Parquet chunks.

		The dukascopy-python helper performs blocking HTTP requests, so each fetch is
		offloaded to a thread. Chunked responses are normalized, validated for timestamp
		continuity, and immediately persisted as temporary Parquet files to keep the event loop responsive.
		while still handling very large histories.

		Returns:
			int: Number of rows written for the configured symbol/timeframe.

		Raises:
			ValueError: If timestamps are missing from the DukasCopy response.
		"""
		expected_total = calculate_expected_candles(self.from_date, self.to_date, self.timeframe)
		chunk_size = 20000
		interval_delta = timeframe_to_timedelta(self.timeframe)
		total_rows = 0
		current_start = self.from_date

		while current_start < self.to_date:
			current_end = current_start + interval_delta * (chunk_size - 1)
			if current_end > self.to_date:
				current_end = self.to_date
			pandas_df = await asyncio.to_thread(self._fetch_range_sync, current_start, current_end)
			if pandas_df is None or pandas_df.empty:
				if total_rows == 0:
					break
				current_start = current_end + interval_delta
				await asyncio.sleep(0.5)
				continue

			pandas_df = pandas_df.copy().reset_index()
			if "index" in pandas_df.columns:
				pandas_df.rename(columns={"index": "timestamp"}, inplace=True)
			if "timestamp" not in pandas_df.columns:
				raise ValueError("Timestamp column missing from DukasCopy response.")

			pandas_df["timestamp"] = pd.to_datetime(pandas_df["timestamp"], utc=True, errors="coerce")
			pandas_df.dropna(subset=["timestamp"], inplace=True)
			pandas_df.drop_duplicates(subset="timestamp", keep="last", inplace=True)
			pandas_df.sort_values("timestamp", inplace=True)

			rows = self._write_chunk(pandas_df)
			total_rows += rows

			if expected_total > 0:
				progress = min(100.0, (self._rows_persisted / expected_total) * 100)
				self._emit_progress(
					f"DukasCopy download: {progress:.1f}% "
					f"({self._rows_persisted}/{expected_total} rows)"
				)
			else:
				self._emit_progress(
					f"DukasCopy download: {self._rows_persisted} rows"
				)

			last_ts_dt = self._coerce_to_datetime(pandas_df["timestamp"].iloc[-1])
			if last_ts_dt is not None:
				next_start = last_ts_dt + interval_delta
			else:
				next_start = current_end + interval_delta
			current_start = max(next_start, current_end + interval_delta)
			if current_start > self.to_date:
				break
			await asyncio.sleep(0.5)

		return total_rows

	def _fetch_range_sync(self, start: datetime, end: datetime) -> pd.DataFrame:
		"""Invoke the blocking dukascopy-python client for a time range."""
		return dukascopy.fetch(
			self.symbol,
			self._dukascopy_timeframe,
			self._dukascopy_price_side,
			start,
			end,
		)

	def prep_downloaded_data(self, df_pd: pd.DataFrame) -> pl.DataFrame:
		"""Convert dukascopy-python results into the canonical Parquet schema."""
		df_pd = df_pd.copy().reset_index(drop=True)
		if "index" in df_pd.columns:
			df_pd.rename(columns={"index": "timestamp"}, inplace=True)
		df_pd = _normalize_pandas_for_polars(
			df_pd,
			timestamp_column="timestamp",
			numeric_columns=_OHLCV_COLUMNS,
		)
		df: pl.DataFrame = pl.from_pandas(df_pd, include_index=False)

		df = df.with_columns(
			pl.col("timestamp")
			.cast(pl.Datetime("ms"))
			.dt.replace_time_zone("UTC")
		)
		lower_bound = _as_utc_timestamp(pd.Timestamp(self.from_date)).to_pydatetime()
		upper_bound = _as_utc_timestamp(pd.Timestamp(self.to_date)).to_pydatetime()
		df = df.filter(
			(pl.col("timestamp") >= pl.lit(lower_bound)) &
			(pl.col("timestamp") < pl.lit(upper_bound))
		)
		df = df.with_columns(
			pl.col("open").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("high").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("low").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("close").cast(pl.Decimal(precision=38, scale=6)),
			pl.col("volume").cast(pl.Decimal(precision=38, scale=6)),
		)
		return df

def map_to_internal_source(raw_source: str) -> str:
	"""Normalize user-facing names to internal identifiers."""

	lowered = raw_source.lower().strip()
	mapping = constants.SOURCE_MAPPING
	if lowered not in mapping:
		raise ValueError(f"Unknown data source: {raw_source}")
	return mapping[lowered]


def get_source_instance(
	displayed_source: str,
	internal_source: str,
	symbol: str,
	timeframe: str,
	from_date: datetime,
	to_date: datetime,
	asset_type: Optional[str] = None,
) -> DataSource:
	"""Instantiate the concrete ``DataSource`` subclass for the requested provider."""
	if hasattr(ccxt, internal_source):
		return CCXTExchange(
			displayed_source=displayed_source,
			internal_source=internal_source,
			symbol=symbol,
			timeframe=timeframe,
			from_date=from_date,
			to_date=to_date,
			asset_type=asset_type,
		)
	if internal_source == "dukascopy":
		return DukasCopyBank(
			displayed_source=displayed_source,
			internal_source=internal_source,
			symbol=symbol,
			timeframe=timeframe,
			from_date=from_date,
			to_date=to_date,
			asset_type=asset_type,
		)
	if internal_source == "investing":
		return InvestingComSource(
			displayed_source=displayed_source,
			internal_source=internal_source,
			symbol=symbol,
			timeframe=timeframe,
			from_date=from_date,
			to_date=to_date,
			asset_type=asset_type,
		)
	raise ValueError(
		f"Unknown source type: {displayed_source}. Supported sources: {constants.DATA_SOURCES}"
	)


async def handle_data_download(
	session: AsyncSession,
	source: str,
	symbols: Sequence[str],
	timeframes: Sequence[str],
	from_date: datetime,
	to_date: datetime,
	task_id: Optional[str] = None,
	asset_type: Optional[str] = None,
	**kwargs: object,
) -> dict:
	"""Coordinate downloads for every symbol/timeframe combination in the request.

	The function normalizes the payload, maps the public source name to an internal
		provider, and iterates through each symbol/timeframe pair. For every combination it
		creates the appropriate :class:`DataSource`, delegates to
		:meth:`DataSource.download_and_store`, and tracks both successes and failures. All
		progress updates are funneled to ``task_manager`` so the GUI can surface live status
		without polling every provider individually.

	Args:
		session: Async SQLAlchemy session used to persist metadata.
		source: User-facing data source name (e.g., ``binance``).
		symbols: Symbols or tickers requested for download.
		timeframes: Candle intervals requested for download.
		from_date: Inclusive UTC start datetime for the download window.
		to_date: Exclusive UTC end datetime for the download window.
		task_id: Optional identifier for pushing progress updates via ``task_manager``.
		asset_type: Optional instrument category required by some providers.
		**kwargs: Additional flags forwarded to specific source implementations.

	Returns:
		dict: A bundle describing successes, failures, and overall summary stats.

	Raises:
		ValueError: If inputs are incomplete or invalid for the chosen provider.
		RuntimeError: If every download attempt fails.
	"""
	internal_source = map_to_internal_source(source)

	if internal_source == "investing" and not asset_type:
		raise ValueError("asset_type is required for Investing.com data source")

	symbol_list = [s.strip() for s in symbols if s and s.strip()]
	timeframe_list = [tf.strip() for tf in timeframes if tf and tf.strip()]
	if not symbol_list or not timeframe_list:
		raise ValueError("At least one symbol and one timeframe are required for download.")

	combinations: list[tuple[str, str]] = [
		(symbol_value, timeframe_value)
		for symbol_value in symbol_list
		for timeframe_value in timeframe_list
	]
	if not combinations:
		raise ValueError("No symbol/timeframe combinations generated for download.")

	from services.task_manager import task_manager  # local import to avoid cycle
	task_mgr = task_manager if task_id else None

	if task_mgr and task_id:
		task_mgr.update_progress(
			task_id,
			progress_message=f"Preparing {len(combinations)} download job(s)...",
			rows_fetched=0,
			batches_completed=0,
		)

	success_items: list[dict[str, Any]] = []
	failure_items: list[dict[str, Any]] = []
	total_rows = 0

	for index, (symbol_value, timeframe_value) in enumerate(combinations, start=1):
		source_instance = get_source_instance(
			displayed_source=source,
			internal_source=internal_source,
			symbol=symbol_value,
			timeframe=timeframe_value,
			from_date=from_date,
			to_date=to_date,
			asset_type=asset_type,
		)
		if task_mgr and task_id:
			task_mgr.update_progress(
				task_id,
				progress_message=f"[{index}/{len(combinations)}] Fetching {symbol_value} @ {timeframe_value}...",
				rows_fetched=total_rows,
				batches_completed=len(success_items),
			)
		try:
			result = await source_instance.download_and_store(
				session=session,
				task_id=task_id,
				**kwargs,
			)
		except Exception as exc:
			failure_items.append(
				{
					"symbol": symbol_value,
					"timeframe": timeframe_value,
					"error": str(exc),
				}
			)
			if task_mgr and task_id:
				task_mgr.update_progress(
					task_id,
					progress_message=f"❌ {symbol_value} {timeframe_value}: {exc}",
					rows_fetched=total_rows,
					batches_completed=len(success_items),
				)
			continue
		finally:
			if isinstance(source_instance, CCXTExchange):
				await source_instance.close()

		result["status"] = "success"
		success_items.append(result)
		row_count = int(result.get("row_count", 0) or 0)
		total_rows += row_count
		if task_mgr and task_id:
			task_mgr.update_progress(
				task_id,
				progress_message=f"✅ {symbol_value} {timeframe_value} ({row_count} rows)",
				rows_fetched=total_rows,
				batches_completed=len(success_items),
			)

	if not success_items:
		error_messages = "; ".join(
			f"{entry.get('symbol', '?')} {entry.get('timeframe', '?')}: {entry.get('error', 'unknown error')}"
			for entry in failure_items
		) or "No downloads were executed."
		raise RuntimeError(f"All downloads failed. Details: {error_messages}")

	summary = {
		"total_rows": total_rows,
		"successful": len(success_items),
		"failed": len(failure_items),
		"requested": len(combinations),
	}

	result_bundle = {
		"source": source,
		"symbols": symbol_list,
		"timeframes": timeframe_list,
		"items": success_items,
		"failures": failure_items,
		"summary": summary,
	}

	if task_mgr and task_id:
		task_mgr.update_progress(
			task_id,
			progress_message=(
				f"Completed {len(success_items)}/{len(combinations)} downloads "
				f"({total_rows} rows)."
			),
			rows_fetched=total_rows,
			batches_completed=len(success_items),
		)

	return result_bundle
