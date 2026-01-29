"""
Database-related API endpoints.

Provides CRUD operations for configurations, results, and logs.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from services import db_service
from api.models import (
    DownloadConfigurationResponse,
    DownloadConfigurationCreate,
    BacktestConfigurationResponse,
    BacktestConfigurationCreate,
    BacktestResultResponse,
    BacktestResultsQuery,
    DownloadedDataResponse,
    DeleteDownloadConfigurationsRequest,
    DeleteDownloadConfigurationsResponse,
    DeleteBacktestConfigurationsRequest,
    DeleteBacktestConfigurationsResponse,
    DeleteDownloadedDataRequest,
    DeleteDownloadedDataResponse,
    DeleteBacktestResultsRequest,
    DeleteBacktestResultsResponse,
    ReloadDatabaseResponse,
)
import config
from utils.datetime_utils import format_datetime_string

router = APIRouter()


def _serialize_download_config(config_obj) -> DownloadConfigurationResponse:
    """Convert ORM download configuration to response model."""

    return DownloadConfigurationResponse(
        id=config_obj.id,
        name=config_obj.name,
        source=config_obj.source,
        asset_type=config_obj.asset_type,
        symbol=config_obj.symbol,
        timeframe=config_obj.timeframe,
        from_date=config_obj.from_date,
        to_date=config_obj.to_date,
    )


def _serialize_backtest_config(config_obj) -> BacktestConfigurationResponse:
    """Convert ORM backtest configuration to response model."""

    return BacktestConfigurationResponse(
        id=config_obj.id,
        name=config_obj.name,
        source=config_obj.source,
        asset_type=config_obj.asset_type,
        symbol=config_obj.symbol,
        timeframe=config_obj.timeframe,
        from_date=config_obj.from_date,
        to_date=config_obj.to_date,
        strategy=config_obj.strategy,
        strat_params=config_obj.strat_params,
    )


def _serialize_downloaded_data(record) -> DownloadedDataResponse:
    """Convert ORM downloaded data entry to response model."""

    return DownloadedDataResponse(
        id=record.id,
        symbol=record.symbol,
        source=record.source,
        asset_type=record.asset_type,
        timeframe=record.timeframe,
        from_date=record.from_date,
        to_date=record.to_date,
    )


def _serialize_backtest_result(record) -> BacktestResultResponse:
    """Convert ORM backtest result entry to response model."""

    def _fmt(dt_value):
        if dt_value is None:
            return None
        return format_datetime_string(dt_value)

    return BacktestResultResponse(
        id=record.id,
        name=record.name,
        source=record.source,
        asset_type=record.asset_type,
        symbol=record.symbol,
        timeframe=record.timeframe,
        from_date=record.from_date,
        to_date=record.to_date,
        strategy=record.strategy,
        strat_params=record.strat_params,
        results_json=record.results_json,
        return_value=record.return_value,
        cagr=record.cagr,
        sharpe_ratio=record.sharpe_ratio,
        max_drawdown=record.max_drawdown,
        number_of_trades=record.number_of_trades,
        winrate=record.winrate,
        profit_factor=record.profit_factor,
        plot=record.plot,
        execution_time_seconds=record.execution_time_seconds,
        started_at=_fmt(record.started_at),
        completed_at=_fmt(record.completed_at),
    )


@router.get("/list_download_configurations", response_model=List[DownloadConfigurationResponse])
async def list_download_configurations(db: AsyncSession = Depends(get_db)) -> List[DownloadConfigurationResponse]:
    """Return all persisted download configurations with their full metadata.

    Args:
        db: Async SQLAlchemy session injected by FastAPI.

    Returns:
        list[DownloadConfigurationResponse]: All download configurations, including IDs
        and normalized date ranges.
    """
    configs = await db_service.get_all_download_configurations(db)
    return [_serialize_download_config(config) for config in configs]


@router.get("/list_backtest_configurations", response_model=List[BacktestConfigurationResponse])
async def list_backtest_configurations(db: AsyncSession = Depends(get_db)) -> List[BacktestConfigurationResponse]:
    """Return every stored backtest configuration with strategy metadata."""
    configs = await db_service.get_all_backtest_configurations(db)

    return [_serialize_backtest_config(config) for config in configs]


@router.get("/list_backtest_results", response_model=List[BacktestResultResponse])
async def list_backtest_results(db: AsyncSession = Depends(get_db)) -> List[BacktestResultResponse]:
    """Return all recorded backtest executions with formatted timestamps."""
    records = await db_service.get_all_backtest_results(db)
    return [_serialize_backtest_result(record) for record in records]


@router.post("/search_backtest_results", response_model=List[BacktestResultResponse])
async def search_backtest_results(
    query: BacktestResultsQuery,
    db: AsyncSession = Depends(get_db),
) -> List[BacktestResultResponse]:
    """Return backtest results filtered by symbol, strategy, and timeframe.

    Args:
        query: Typed payload produced by the GUI containing optional lists of
            symbols, strategies, and timeframes to match.
        db: Async SQLAlchemy session injected by FastAPI.

    Returns:
        list[BacktestResultResponse]: Results ordered by completion timestamp
        (descending) so the newest executions appear first in the GUI.
    """

    records = await db_service.search_backtest_results(
        db,
        symbols=query.symbols,
        strategies=query.strategies,
        timeframes=query.timeframes,
    )
    return [_serialize_backtest_result(record) for record in records]


@router.get("/list_downloaded_data", response_model=List[DownloadedDataResponse])
async def list_downloaded_data(db: AsyncSession = Depends(get_db)) -> List[DownloadedDataResponse]:
    """Return metadata for each downloaded dataset tracked in the database.

    Args:
        db: Async SQLAlchemy session injected by FastAPI.

    Returns:
        list[DownloadedDataResponse]: Includes symbol, timeframe, and normalized date span.
    """
    data_records = await db_service.get_all_downloaded_data(db)
    
    return [_serialize_downloaded_data(record) for record in data_records]


@router.get("/get_download_configuration_by_name", response_model=DownloadConfigurationResponse)
async def get_download_configuration_by_name(
    config_name: str,
    db: AsyncSession = Depends(get_db)
) -> DownloadConfigurationResponse:
    """Fetch a specific download configuration by name.

    Args:
        config_name: Human-friendly configuration identifier.
        db: Async SQLAlchemy session injected by FastAPI.

    Returns:
        DownloadConfigurationResponse: Configuration payload ready for client rendering.

    Raises:
        HTTPException: If the requested configuration does not exist.
    """
    config = await db_service.get_download_configuration_by_name(db, config_name)
    
    if not config:
        raise HTTPException(status_code=404, detail=f"Configuration {config_name} not found")
    
    return _serialize_download_config(config)


@router.get("/get_backtest_configuration_by_name", response_model=BacktestConfigurationResponse)
async def get_backtest_configuration_by_name(
    config_name: str,
    db: AsyncSession = Depends(get_db)
) -> BacktestConfigurationResponse:
    """Fetch a specific backtest configuration, including strategy metadata."""
    config = await db_service.get_backtest_configuration_by_name(db, config_name)

    if not config:
        raise HTTPException(status_code=404, detail=f"Configuration {config_name} not found")

    return _serialize_backtest_config(config)


@router.post("/add_download_configuration", status_code=201, response_model=DownloadConfigurationResponse)
async def add_download_configuration(
    config: DownloadConfigurationCreate,
    db: AsyncSession = Depends(get_db),
) -> DownloadConfigurationResponse:
    """Persist a new download configuration provided by the client payload."""
    
    config_obj = await db_service.add_download_configuration(
        db,
        config.name,
        config.source,
        config.symbol,
        config.timeframe,
        config.from_date,
        config.to_date,
        config.asset_type,
    )
    
    return _serialize_download_config(config_obj)


@router.post("/add_backtest_configuration", status_code=201, response_model=BacktestConfigurationResponse)
async def add_backtest_configuration(
    config: BacktestConfigurationCreate,
    db: AsyncSession = Depends(get_db),
) -> BacktestConfigurationResponse:
    """Persist a new backtest configuration together with strategy parameters."""

    config_obj = await db_service.add_backtest_configuration(
        db,
        config.name,
        config.source,
        config.symbol,
        config.timeframe,
        config.from_date,
        config.to_date,
        config.strategy,
        config.strat_params,
        config.asset_type,
    )

    return _serialize_backtest_config(config_obj)


@router.delete("/delete_download_configurations", response_model=DeleteDownloadConfigurationsResponse)
async def delete_download_configurations(
    request: DeleteDownloadConfigurationsRequest,
    db: AsyncSession = Depends(get_db),
) -> DeleteDownloadConfigurationsResponse:
    """Delete multiple download configuration rows in a single call.

    Args:
        request: Typed payload containing the IDs targeted for deletion.
        db: Async SQLAlchemy session injected by FastAPI.

    Returns:
        DeleteDownloadConfigurationsResponse: Includes the count of records removed
        and echoes the input IDs for auditing.
    """
    deleted_count = await db_service.delete_download_configurations(db, request.config_ids)
    
    return DeleteDownloadConfigurationsResponse(
        deleted_count=deleted_count,
        config_ids=request.config_ids
    )


@router.delete("/delete_backtest_configurations", response_model=DeleteBacktestConfigurationsResponse)
async def delete_backtest_configurations(
    request: DeleteBacktestConfigurationsRequest,
    db: AsyncSession = Depends(get_db),
) -> DeleteBacktestConfigurationsResponse:
    """Delete multiple backtest configuration rows in a single call."""
    deleted_count = await db_service.delete_backtest_configurations(db, request.config_ids)

    return DeleteBacktestConfigurationsResponse(
        deleted_count=deleted_count,
        config_ids=request.config_ids,
    )


@router.delete("/delete_backtest_results", response_model=DeleteBacktestResultsResponse)
async def delete_backtest_results(
    request: DeleteBacktestResultsRequest,
    db: AsyncSession = Depends(get_db),
) -> DeleteBacktestResultsResponse:
    """Delete persisted backtest result rows.

    Args:
        request: Typed payload listing the ``BacktestResult`` IDs selected in
            the GUI results table.
        db: Async SQLAlchemy session injected by FastAPI.

    Returns:
        DeleteBacktestResultsResponse: Echoes the targeted IDs and reports the
        number of rows removed so the client can reconcile its table state.
    """

    deleted_count = await db_service.delete_backtest_results(db, request.result_ids)
    return DeleteBacktestResultsResponse(
        deleted_count=deleted_count,
        result_ids=request.result_ids,
    )


@router.delete("/delete_downloaded_data", response_model=DeleteDownloadedDataResponse)
async def delete_downloaded_data(
    request: DeleteDownloadedDataRequest,
    db: AsyncSession = Depends(get_db),
) -> DeleteDownloadedDataResponse:
    """Remove downloaded data rows and best-effort delete corresponding Parquet files.

    Args:
        request: Typed payload containing the downloaded data IDs to purge.
        db: Async SQLAlchemy session injected by FastAPI.

    Returns:
        DeleteDownloadedDataResponse: Includes deleted record count, deleted file count,
        and echoes the targeted IDs for clients to reconcile state.

    Notes:
        File deletions are attempted for each dataset; failures are silently ignored so
        that database cleanup is not blocked by missing files.
    """
    from data_store.data_store import ParquetDataStore
    
    # First, fetch the records to get file paths
    records = await db_service.get_downloaded_data_by_ids(db, request.data_ids)
    
    # Delete Parquet files
    files_deleted = 0
    for record in records:
        try:
            if ParquetDataStore.delete_data_file(
                source=record.source,
                symbol=record.symbol,
                timeframe=record.timeframe,
                from_date=record.from_date,
                to_date=record.to_date,
                asset_type=record.asset_type,
            ):
                files_deleted += 1
        except Exception:
            # Continue even if file deletion fails (file might not exist)
            pass
    
    # Delete database records
    deleted_count = await db_service.delete_downloaded_data(db, request.data_ids)
    
    return DeleteDownloadedDataResponse(
        deleted_count=deleted_count,
        data_ids=request.data_ids,
        files_deleted=files_deleted,
    )


@router.post("/reload_database", response_model=ReloadDatabaseResponse)
async def reload_database() -> ReloadDatabaseResponse:
    """Recreate database connections after `.env` changes.

    Returns:
        ReloadDatabaseResponse: Contains a success message and public connection info.

    Notes:
        The settings cache is cleared, the async engine is rebuilt, and the schema is
        reinitialized to ensure both server and GUI processes consume the latest config.
    """
    from db import database
    
    # Refresh settings from .env
    config.refresh_settings()
    
    # Reinitialize database engine with new settings
    await database.reinit_db()
    
    # Get the new database URL (without sensitive info)
    new_settings = config.get_settings()
    db_info = {
        "local_database_path": new_settings.local_database_path,
    }
    
    return ReloadDatabaseResponse(
        status="success",
        message="Database reloaded successfully",
        config=db_info,
    )



