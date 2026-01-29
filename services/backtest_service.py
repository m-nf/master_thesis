"""Async backtest execution helpers powered by the `backtesting` package."""

from __future__ import annotations

import asyncio
import logging
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import polars as pl
from backtesting import Backtest, Strategy
from backtesting.lib import crossover

try:  # pragma: no cover - optional dependency import guard
	from bokeh.embed import file_html
	from bokeh.resources import CDN
except ModuleNotFoundError:  # pragma: no cover - handled gracefully at runtime
	file_html = None  # type: ignore[assignment]
	CDN = None  # type: ignore[assignment]
from sqlalchemy.ext.asyncio import AsyncSession

from data_store.data_store import ParquetDataStore
from services import db_service
from services.download_service import map_to_internal_source
from services.task_manager import task_manager
from utils.datetime_utils import format_datetime_string


logger = logging.getLogger(__name__)


class StrategyRegistryError(ValueError):
	"""Raised when an unknown strategy name is requested."""


class TestingSmaStrategy(Strategy):
	"""Simple SMA crossover example strategy."""

	fast_window = 30
	slow_window = 50

	def init(self) -> None:  # type: ignore[override]
		close_series = self.data.Close
		self.fast = self.I(simple_moving_average, close_series, self.fast_window)
		self.slow = self.I(simple_moving_average, close_series, self.slow_window)

	def next(self) -> None:  # type: ignore[override]
		if crossover(self.fast, self.slow):  # type: ignore[arg-type]
			self.position.close()
			self.buy()
		elif crossover(self.slow, self.fast):  # type: ignore[arg-type]
			self.position.close()
			self.sell()


STRATEGY_REGISTRY: Dict[str, type[Strategy]] = {
	"SMA strategy": TestingSmaStrategy,
}


@dataclass
class BacktestJob:
	symbol: str
	timeframe: str


def simple_moving_average(values, window: int):
	"""Return a rolling mean compatible with backtesting Strategy.I helper."""
	series = pd.Series(values)
	return series.rolling(window=window, min_periods=window).mean().to_numpy()


def _to_naive_utc(value: datetime) -> datetime:
	"""Convert aware datetimes to naive UTC for consistent comparisons."""
	if value.tzinfo is None or value.tzinfo.utcoffset(value) is None:
		return value
	return value.astimezone(timezone.utc).replace(tzinfo=None)


def _describe_dataset_gap(
		data: pl.DataFrame,
		expected_start: datetime,
		expected_end: datetime,
	) -> Optional[str]:
	"""Return a human-readable description if dataset timestamps miss requested bounds."""
	if data.is_empty():
		return "Dataset contains no rows."
	if "timestamp" not in data.columns:
		return "Dataset missing timestamp column."
	timestamp_col = data.get_column("timestamp")
	actual_start = timestamp_col.min()
	actual_end = timestamp_col.max()
	if not isinstance(actual_start, datetime) or not isinstance(actual_end, datetime):
		return "Dataset timestamps unavailable."
	actual_start = _to_naive_utc(actual_start)
	actual_end = _to_naive_utc(actual_end)
	expected_start = _to_naive_utc(expected_start)
	expected_end = _to_naive_utc(expected_end)
	segments: list[str] = []
	if actual_start > expected_start:
		segments.append(
			f"starts at {actual_start.isoformat()} (requested start {expected_start.isoformat()})"
		)
	if actual_end < expected_end:
		segments.append(
			f"ends at {actual_end.isoformat()} (requested end {expected_end.isoformat()})"
		)
	if not segments:
		return None
	return "Data coverage incomplete; " + " and ".join(segments)


def _require_strategy(name: str) -> type[Strategy]:
	try:
		return STRATEGY_REGISTRY[name]
	except KeyError as exc:
		raise StrategyRegistryError(
			f"Strategy '{name}' is not registered. Available: {', '.join(STRATEGY_REGISTRY)}"
		) from exc



def _build_dataset_path(
	*,
	source: str,
	symbol: str,
	timeframe: str,
	from_date: str,
	to_date: str,
	asset_type: Optional[str],
) -> Path:
	"""Return the on-disk dataset path for a backtest run."""
	internal_source = map_to_internal_source(source)
	return ParquetDataStore.build_data_path(
		source=internal_source,
		symbol=symbol,
		timeframe=timeframe,
		from_date=from_date,
		to_date=to_date,
		asset_type=asset_type,
	)


def _load_price_frame(file_path: Path) -> Tuple[pl.DataFrame, int]:
	"""Read and validate a stored dataset before running the strategy pipeline.

	The helper enforces the canonical schema expected by the strategy runners by
	checking for required columns, adding a zero ``volume`` column when missing,
	casting to floating-point types, and sorting by timestamp. Returning both the
	Polars frame and its row count allows callers to log granular progress without
	performing a second pass over the data.
	"""
	if not file_path.exists():
		raise FileNotFoundError(f"Dataset not found at {file_path}")

	frame = ParquetDataStore.read_file(file_path)
	required_columns = {"timestamp", "open", "high", "low", "close"}
	missing = required_columns - set(frame.columns)
	if missing:
		raise ValueError(f"Dataset missing required columns: {', '.join(sorted(missing))}")

	if "volume" not in frame.columns:
		frame = frame.with_columns(pl.lit(0).alias("volume"))

	df = (
		frame.select([
			pl.col("timestamp"),
			pl.col("open"),
			pl.col("high"),
			pl.col("low"),
			pl.col("close"),
			pl.col("volume"),
		])
		.sort("timestamp")
		.with_columns(
			pl.col("timestamp").cast(pl.Datetime("us")),
			pl.col("open").cast(pl.Float64()),
			pl.col("high").cast(pl.Float64()),
			pl.col("low").cast(pl.Float64()),
			pl.col("close").cast(pl.Float64()),
			pl.col("volume").cast(pl.Float64()),
		)
	)

	df = df.drop_nulls(subset=["timestamp", "open", "high", "low", "close", "volume"])
	if df.is_empty():
		raise ValueError("Dataset produced no rows after cleaning.")

	return df, df.height


def _prepare_pandas_dataset(dataset: pl.DataFrame) -> pd.DataFrame:
	"""Convert a cleaned Polars frame to the pandas format required by Backtest.

	Backtesting.py expects OHLCV columns with capitalized names indexed by naive
	``datetime`` values. This function renames columns, moves the timestamp into
	the index (stripping timezone information), and ensures rows are sorted so the
	engine can replay them deterministically.
	"""
	pdf = dataset.rename(
		{
			"open": "Open",
			"high": "High",
			"low": "Low",
			"close": "Close",
			"volume": "Volume",
		}
	).to_pandas()
	timestamps = pd.DatetimeIndex(pd.to_datetime(pdf["timestamp"], utc=True)).tz_convert(None)
	pdf.drop(columns=["timestamp"], inplace=True)
	pdf.index = timestamps
	pdf.sort_index(inplace=True)
	return pdf


def _coerce_stat_value(value: Any) -> Any:
	"""Convert Backtesting.py stat values into JSON-serializable primitives."""
	if value is None or isinstance(value, (int, float, str, bool)):
		return value
	if isinstance(value, datetime):
		return value.isoformat()
	try:
		return float(value)
	except (TypeError, ValueError):
		return str(value)


def _render_plot_html(backtest: Backtest) -> Optional[str]:
	"""Render the Backtesting.py plot as an embeddable HTML string."""

	if file_html is None or CDN is None:
		return None

	try:
		figure = backtest.plot(open_browser=False)
	except Exception as exc:  # pragma: no cover - visualization best-effort
		logger.debug("Backtest plot rendering failed: %s", exc)
		return None

	try:
		return file_html(figure, CDN, "Backtest Result")
	except Exception as exc:  # pragma: no cover - visualization best-effort
		logger.debug("Serializing backtest plot failed: %s", exc)
		return None


def _safe_float(value: Any) -> Optional[float]:
	"""Best-effort conversion of metric values to floats."""
	if value is None:
		return None
	try:
		result = float(value)
	except (TypeError, ValueError):
		return None
	if math.isnan(result):
		return None
	return result


def _safe_int(value: Any) -> Optional[int]:
	"""Convert values to integers when possible."""
	if value is None:
		return None
	try:
		return int(value)
	except (TypeError, ValueError):
		return None


def _extract_backtest_metrics(stats: Dict[str, Any]) -> Dict[str, Any]:
	"""Map Backtesting.py stats to dedicated DB columns."""
	return {
		"return_value": _safe_float(stats.get("Return [%]")),
		"cagr": _safe_float(stats.get("CAGR [%]")),
		"sharpe_ratio": _safe_float(stats.get("Sharpe Ratio")),
		"max_drawdown": _safe_float(stats.get("Max. Drawdown [%]")),
		"number_of_trades": _safe_int(stats.get("# Trades")),
		"winrate": _safe_float(stats.get("Win Rate [%]")),
		"profit_factor": _safe_float(stats.get("Profit Factor")),
		"plot": stats.get("plot_html") or stats.get("plot"),
	}


def _run_strategy(
	*,
	dataset: pl.DataFrame,
	strategy_cls: type[Strategy],
	strat_params: Dict[str, Any],
) -> Dict[str, Any]:
	"""Execute the configured backtesting strategy on the provided dataset.

	The Polars dataset is converted to pandas, fed into Backtesting.py, and run
	with normalized strategy parameters (cash, commission fall back to defaults).
	The resulting statistics object is coerced into plain Python primitives so it
	can be serialized to JSON and stored inside the database.
	"""
	pandas_dataset = _prepare_pandas_dataset(dataset)
	bt = Backtest(
		pandas_dataset,
		strategy_cls,
		cash=strat_params.pop("cash", 10000),
		commission=strat_params.pop("commission", 0.001),
	)
	stats = bt.run(**strat_params)
	stats_dict = {key: _coerce_stat_value(value) for key, value in dict(stats).items()}
	plot_html = _render_plot_html(bt)
	if plot_html:
		stats_dict["plot_html"] = plot_html
	return stats_dict


async def run_backtests(
	*,
	session: AsyncSession,
	task_id: str,
	source: str,
	symbols: List[str],
	timeframes: List[str],
	from_date: datetime,
	to_date: datetime,
	strategy: str,
	strat_params: Dict[str, Any],
	asset_type: Optional[str],
) -> Dict[str, Any]:
	"""Execute sequential backtests for each symbol/timeframe combination.

	The coroutine expands every symbol/timeframe pair into jobs, streams progress
	updates through ``task_manager``, loads datasets from disk, executes strategies
	inside worker threads, and persists results back to the database. Each job is
	wrapped in try/except so a single failure does not abort the remaining work;
	callers receive a summary payload suited for API responses.

	Args:
		session: Async SQLAlchemy session used to store results.
		task_id: ``task_manager`` identifier for streaming progress updates.
		source: Data source tied to the downloaded Parquet datasets.
		symbols: List of trading pairs to evaluate.
		timeframes: List of candle intervals to evaluate.
		from_date: Inclusive UTC start datetime.
		to_date: Exclusive UTC end datetime.
		strategy: Registered strategy name (must exist in ``STRATEGY_REGISTRY``).
		strat_params: Strategy parameters forwarded into Backtesting.py.
		asset_type: Optional asset metadata required for dataset lookup.

	Returns:
		Dict[str, Any]: Summary and per-job success/failure lists suitable for API responses.

	Raises:
		StrategyRegistryError: If an unknown strategy identifier is supplied.
	"""

	from_date_str = format_datetime_string(from_date)
	to_date_str = format_datetime_string(to_date)
	strategy_cls = _require_strategy(strategy)

	jobs: List[BacktestJob] = [
		BacktestJob(symbol=symbol, timeframe=timeframe)
		for symbol in symbols
		for timeframe in timeframes
	]

	successes: List[Dict[str, Any]] = []
	failures: List[Dict[str, Any]] = []

	for idx, job in enumerate(jobs, start=1):
		label = f"{job.symbol} ({job.timeframe})"
		task_manager.update_progress(
			task_id,
			progress_message=f"[{idx}/{len(jobs)}] Loading data for {label}...",
		)

		try:
			file_path = _build_dataset_path(
				source=source,
				symbol=job.symbol,
				timeframe=job.timeframe,
				from_date=from_date_str,
				to_date=to_date_str,
				asset_type=asset_type,
			)
			if not file_path.exists():
				missing_msg = (
					f"No downloaded data for {job.symbol} ({job.timeframe}) between "
					f"{from_date_str} and {to_date_str}. Please download data first."
				)
				failures.append(
					{
						"symbol": job.symbol,
						"timeframe": job.timeframe,
						"error": missing_msg,
					}
				)
				task_manager.update_progress(
					task_id,
					progress_message=f"ℹ️ {missing_msg}",
				)
				continue
			dataset, row_count = await asyncio.to_thread(_load_price_frame, file_path)
			gap_message = _describe_dataset_gap(dataset, from_date, to_date)
			if gap_message:
				task_manager.update_progress(
					task_id,
					progress_message=f"⚠️ {label}: {gap_message}",
				)
			task_manager.update_progress(
				task_id,
				progress_message=f"[{idx}/{len(jobs)}] Running strategy for {label}...",
			)
			job_started_at = datetime.utcnow()
			stats = await asyncio.to_thread(
				_run_strategy,
				dataset=dataset,
				strategy_cls=strategy_cls,
				strat_params=strat_params.copy(),
			)
			job_completed_at = datetime.utcnow()
			execution_time = (job_completed_at - job_started_at).total_seconds()
			metrics = _extract_backtest_metrics(stats)

			await db_service.add_backtest_result(
				session=session,
				name=f"{strategy}-{job.symbol}-{job.timeframe}",
				source=source,
				symbol=job.symbol,
				timeframe=job.timeframe,
				from_date=from_date_str,
				to_date=to_date_str,
				strategy=strategy,
				strat_params=strat_params,
				results_json=stats,
				asset_type=asset_type,
				execution_time_seconds=execution_time,
				started_at=job_started_at,
				completed_at=job_completed_at,
				return_value=metrics["return_value"],
				cagr=metrics["cagr"],
				sharpe_ratio=metrics["sharpe_ratio"],
				max_drawdown=metrics["max_drawdown"],
				number_of_trades=metrics["number_of_trades"],
				winrate=metrics["winrate"],
				profit_factor=metrics["profit_factor"],
				plot=metrics["plot"],
			)

			successes.append(
				{
					"symbol": job.symbol,
					"timeframe": job.timeframe,
					"rows": row_count,
					"status": "completed",
					"metrics": {
						"Return [%]": stats.get("Return [%]"),
						"Win Rate [%]": stats.get("Win Rate [%]"),
						"Equity Final [$]": stats.get("Equity Final [$]"),
					},
				}
			)
			task_manager.update_progress(
				task_id,
				progress_message=f"✅ {label} ({row_count} rows)",
			)

		except ValueError as exc:
			failure_msg = (
				f"No usable data for {job.symbol} ({job.timeframe}) between "
				f"{from_date_str} and {to_date_str}: {exc}"
			)
			failures.append(
				{
					"symbol": job.symbol,
					"timeframe": job.timeframe,
					"error": failure_msg,
				}
			)
			task_manager.update_progress(
				task_id,
				progress_message=f"ℹ️ {failure_msg}",
			)
			continue
		except Exception as exc:
			failures.append(
				{
					"symbol": job.symbol,
					"timeframe": job.timeframe,
					"error": str(exc),
				}
			)
			task_manager.update_progress(
				task_id,
				progress_message=f"❌ {label}: {exc}",
			)

	summary = {
		"total": len(jobs),
		"successful": len(successes),
		"failed": len(failures),
		"strategy": strategy,
	}

	return {
		"summary": summary,
		"items": successes,
		"failures": failures,
	}

