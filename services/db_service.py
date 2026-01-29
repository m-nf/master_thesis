"""
Database service layer.

Pure database CRUD operations for download configurations and downloaded data.
No FastAPI dependencies - reusable by routers, download service, server code, and tests.
"""

from typing import Optional, Sequence, List
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import (
    DownloadedData,
    DownloadConfiguration,
    BacktestConfiguration,
    BacktestResult,
)
from datetime import datetime


async def get_all_download_configurations(session: AsyncSession) -> Sequence[DownloadConfiguration]:
    """
    Fetch all download configurations with all attributes, ordered by name.
    
    Args:
        session: Database session
        
    Returns:
        Sequence of DownloadConfiguration ORM objects (all fields populated)
    """
    result = await session.execute(
        select(DownloadConfiguration).order_by(DownloadConfiguration.name.asc())
    )
    return result.scalars().all()


async def get_all_backtest_configurations(session: AsyncSession) -> Sequence[BacktestConfiguration]:
    """Fetch every backtest configuration ordered alphabetically.

    Args:
        session: Async SQLAlchemy session.

    Returns:
        Sequence[BacktestConfiguration]: All stored backtest configs.
    """
    result = await session.execute(
        select(BacktestConfiguration).order_by(BacktestConfiguration.name.asc())
    )
    return result.scalars().all()


async def get_all_backtest_results(session: AsyncSession) -> Sequence[BacktestResult]:
    """Fetch every stored backtest result ordered by completion time.

    Args:
        session: Async SQLAlchemy session.

    Returns:
        Sequence[BacktestResult]: Results sorted from newest to oldest.
    """
    result = await session.execute(
        select(BacktestResult).order_by(
            BacktestResult.completed_at.desc(),
            BacktestResult.id.desc(),
        )
    )
    return result.scalars().all()


async def search_backtest_results(
    session: AsyncSession,
    *,
    symbols: Optional[List[str]] = None,
    strategies: Optional[List[str]] = None,
    timeframes: Optional[List[str]] = None,
) -> Sequence[BacktestResult]:
    """Fetch backtest results matching the provided filters.

    Args:
        session: Async SQLAlchemy session.
        symbols: Optional whitelist of symbols/pairs to include.
        strategies: Optional whitelist of strategy names.
        timeframes: Optional whitelist of timeframe strings.

    Returns:
        Sequence[BacktestResult]: Records sorted by completion time (newest first).
    """

    query = select(BacktestResult)
    if symbols:
        query = query.where(BacktestResult.symbol.in_(symbols))
    if strategies:
        query = query.where(BacktestResult.strategy.in_(strategies))
    if timeframes:
        query = query.where(BacktestResult.timeframe.in_(timeframes))

    query = query.order_by(
        BacktestResult.completed_at.desc(),
        BacktestResult.id.desc(),
    )

    result = await session.execute(query)
    return result.scalars().all()


async def get_all_downloaded_data(session: AsyncSession) -> Sequence[DownloadedData]:
    """
    Fetch all downloaded data records with all attributes, ordered by symbol.
    
    Args:
        session: Database session
        
    Returns:
        Sequence of DownloadedData ORM objects (all fields populated)
    """
    result = await session.execute(
        select(DownloadedData).order_by(DownloadedData.symbol.asc())
    )
    return result.scalars().all()


async def get_download_configuration_by_name(
    session: AsyncSession,
    config_name: str
) -> Optional[DownloadConfiguration]:
    """Fetch a single download configuration by its unique name.

    Args:
        session: Async SQLAlchemy session.
        config_name: Human-readable configuration name provided by clients.

    Returns:
        DownloadConfiguration | None: ORM instance if present, else ``None``.
    """
    result = await session.execute(
        select(DownloadConfiguration).where(DownloadConfiguration.name == config_name)
    )
    return result.scalars().first()


async def get_backtest_configuration_by_name(
    session: AsyncSession,
    config_name: str
) -> Optional[BacktestConfiguration]:
    """Fetch a single backtest configuration by its unique name."""
    result = await session.execute(
        select(BacktestConfiguration).where(BacktestConfiguration.name == config_name)
    )
    return result.scalars().first()


async def add_downloaded_data(
    session: AsyncSession,
    symbol: str,
    source: str,
    timeframe: str,
    from_date: str,
    to_date: str,
    asset_type: Optional[str] = None,
) -> DownloadedData:
    """
    Add a new downloaded data record.
    
    Args:
        session: Database session
        symbol: Symbol/ticker
        source: Data source (e.g., "yahoo", "binance")
        asset_type: Optional asset type (e.g., "stock", "crypto")
        timeframe: Timeframe (e.g., '1d', '1h')
        from_date: Start date
        to_date: End date
        
    Returns:
        Created DownloadedData object with generated ID
    """
    metadata = DownloadedData(
        symbol=symbol,
        source=source,
        asset_type=asset_type,
        timeframe=timeframe,
        from_date=from_date,
        to_date=to_date,
    )
    
    session.add(metadata)
    await session.commit()
    await session.refresh(metadata)
    
    return metadata


async def add_download_configuration(
    session: AsyncSession,
    name: str,
    source: str,
    symbol: str,
    timeframe: str,
    from_date: str,
    to_date: str,
    asset_type: Optional[str] = None,
) -> DownloadConfiguration:
    """
    Add a new download configuration.
    
    Args:
        session: Database session
        name: Configuration name
        source: Data source (e.g., "yahoo", "ccxt")
        asset_type: Optional asset type (e.g., "stock", "crypto")
        symbol: Symbol/ticker
        timeframe: Timeframe (e.g., '1d', '1h')
        from_date: Start date
        to_date: End date
        
    Returns:
        Created DownloadConfiguration object with generated ID
    """
    config = DownloadConfiguration(
        name=name,
        source=source,
        asset_type=asset_type,
        symbol=symbol,
        timeframe=timeframe,
        from_date=from_date,
        to_date=to_date,
    )
    
    session.add(config)
    await session.commit()
    await session.refresh(config)
    
    return config


async def add_backtest_configuration(
    session: AsyncSession,
    name: str,
    source: str,
    symbol: str,
    timeframe: str,
    from_date: str,
    to_date: str,
    strategy: str,
    strat_params: dict,
    asset_type: Optional[str] = None,
) -> BacktestConfiguration:
    """Persist a backtest configuration and return the refreshed ORM object.

    Args:
        session: Async SQLAlchemy session.
        name: Configuration name shown in the GUI.
        source: Data source identifier.
        symbol: Trading pair or ticker symbol.
        timeframe: Candle interval string (e.g., ``1m``).
        from_date: UTC ISO string representing the start of the dataset.
        to_date: UTC ISO string representing the end of the dataset.
        strategy: Backtest strategy identifier.
        strat_params: Arbitrary JSON-like parameters consumed by the strategy.
        asset_type: Optional asset category metadata.

    Returns:
        BacktestConfiguration: Newly created ORM row.
    """
    config = BacktestConfiguration(
        name=name,
        source=source,
        asset_type=asset_type,
        symbol=symbol,
        timeframe=timeframe,
        from_date=from_date,
        to_date=to_date,
        strategy=strategy,
        strat_params=strat_params,
    )

    session.add(config)
    await session.commit()
    await session.refresh(config)

    return config


async def add_backtest_result(
    session: AsyncSession,
    *,
    name: str,
    source: str,
    symbol: str,
    timeframe: str,
    from_date: str,
    to_date: str,
    strategy: str,
    strat_params: dict,
    results_json: dict,
    asset_type: Optional[str] = None,
    execution_time_seconds: Optional[float] = None,
    started_at: Optional[datetime] = None,
    completed_at: Optional[datetime] = None,
    return_value: Optional[float] = None,
    cagr: Optional[float] = None,
    sharpe_ratio: Optional[float] = None,
    max_drawdown: Optional[float] = None,
    number_of_trades: Optional[int] = None,
    winrate: Optional[float] = None,
    profit_factor: Optional[float] = None,
    plot: Optional[str] = None,
) -> BacktestResult:
    """Persist a single backtest execution result and return the ORM row.

    Args:
        session: Async SQLAlchemy session.
        name: Human-readable identifier for the result.
        source: Data source from which candles were fetched.
        symbol: Trading pair or ticker symbol.
        timeframe: Candle interval string.
        from_date: UTC ISO range start captured as a string.
        to_date: UTC ISO range end captured as a string.
        strategy: Strategy identifier associated with the run.
        strat_params: Parameters used during execution.
        results_json: Serialized metrics/outcomes of the backtest.
        asset_type: Optional asset classification label.
        execution_time_seconds: Optional duration of the run.
        started_at: Optional timestamp indicating when execution began.
        completed_at: Optional timestamp indicating when execution finished.
        return_value: Optional strategy return percentage.
        cagr: Optional compounded annual growth rate percentage.
        sharpe_ratio: Optional Sharpe ratio for the run.
        max_drawdown: Optional maximum drawdown percentage.
        number_of_trades: Optional trade count for the run.
        winrate: Optional percentage of winning trades.
        profit_factor: Optional profit factor metric.
        plot: Optional serialized HTML plot for later rendering.

    Returns:
        BacktestResult: Refreshed ORM entity with generated primary key.
    """
    record = BacktestResult(
        name=name,
        source=source,
        asset_type=asset_type,
        symbol=symbol,
        timeframe=timeframe,
        from_date=from_date,
        to_date=to_date,
        strategy=strategy,
        strat_params=strat_params,
        results_json=results_json,
        return_value=return_value,
        cagr=cagr,
        sharpe_ratio=sharpe_ratio,
        max_drawdown=max_drawdown,
        number_of_trades=number_of_trades,
        winrate=winrate,
        profit_factor=profit_factor,
        plot=plot,
        execution_time_seconds=execution_time_seconds,
        started_at=started_at,
        completed_at=completed_at,
    )

    session.add(record)
    await session.commit()
    await session.refresh(record)

    return record


async def delete_download_configurations(
    session: AsyncSession,
    config_ids: List[int]
) -> int:
    """
    Delete multiple download configurations by their IDs.
    
    Args:
        session: Database session
        config_ids: List of configuration IDs to delete
        
    Returns:
        Number of rows deleted
    """
    if not config_ids:
        return 0
    
    result = await session.execute(
        delete(DownloadConfiguration).where(DownloadConfiguration.id.in_(config_ids))
    )
    await session.commit()
    
    # Type ignore for rowcount - it exists at runtime but type checker doesn't recognize it
    return result.rowcount if hasattr(result, 'rowcount') else len(config_ids)  # type: ignore


async def delete_backtest_configurations(
    session: AsyncSession,
    config_ids: List[int]
) -> int:
    """Delete one or more backtest configurations by ID.

    Args:
        session: Async SQLAlchemy session.
        config_ids: Primary key values to remove.

    Returns:
        int: Number of rows deleted.
    """
    if not config_ids:
        return 0

    result = await session.execute(
        delete(BacktestConfiguration).where(BacktestConfiguration.id.in_(config_ids))
    )
    await session.commit()

    return result.rowcount if hasattr(result, 'rowcount') else len(config_ids)  # type: ignore


async def delete_backtest_results(
    session: AsyncSession,
    result_ids: List[int],
) -> int:
    """Delete persisted backtest results by primary key."""

    if not result_ids:
        return 0

    result = await session.execute(
        delete(BacktestResult).where(BacktestResult.id.in_(result_ids))
    )
    await session.commit()

    return result.rowcount if hasattr(result, 'rowcount') else len(result_ids)  # type: ignore


async def get_downloaded_data_by_ids(
    session: AsyncSession,
    data_ids: List[int]
) -> Sequence[DownloadedData]:
    """
    Fetch downloaded data records by their IDs (for file deletion before DB delete).
    
    Args:
        session: Database session
        data_ids: List of downloaded data IDs
        
    Returns:
        Sequence of DownloadedData objects
    """
    if not data_ids:
        return []
    
    result = await session.execute(
        select(DownloadedData).where(DownloadedData.id.in_(data_ids))
    )
    return result.scalars().all()


async def delete_downloaded_data(
    session: AsyncSession,
    data_ids: List[int]
) -> int:
    """Delete downloaded data rows referenced by their primary keys.

    Args:
        session: Async SQLAlchemy session.
        data_ids: List of downloaded-data IDs targeted for removal.

    Returns:
        int: Number of rows deleted.
    """
    if not data_ids:
        return 0
    
    result = await session.execute(
        delete(DownloadedData).where(DownloadedData.id.in_(data_ids))
    )
    await session.commit()
    
    return result.rowcount if hasattr(result, 'rowcount') else len(data_ids)  # type: ignore