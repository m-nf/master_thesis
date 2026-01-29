"""
Download API endpoints.

Provides a single unified endpoint for downloading financial data from various sources.
"""

from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from services import download_service
from services.task_manager import task_manager, TaskType, TaskStatus
from api.models import (
    DownloadDataRequest,
    DownloadDataResponse,
    DownloadStatusResponse,
)
from utils.datetime_utils import format_datetime_string, parse_datetime_string

router = APIRouter()


@router.post("/data", status_code=202, response_model=DownloadDataResponse)
async def download_data(
    request: DownloadDataRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> DownloadDataResponse:
    """Queue a background download task and return its tracking metadata.

    Args:
        request: Validated payload describing symbols, timeframes, and date range.
        background_tasks: FastAPI background scheduler used to launch the worker.
        db: Async SQLAlchemy session injected per-request.

    Returns:
        DownloadDataResponse: Contains the queued task ID along with the normalized
        download parameters for immediate feedback to the caller.

    Notes:
        The actual download runs asynchronously; clients must poll the
        ``/download/status/{task_id}`` endpoint to observe progress or completion.
    """
    # Parse dates (already validated by Pydantic)
    from_date = parse_datetime_string(request.from_date)
    to_date = parse_datetime_string(request.to_date)
    from_date_str = format_datetime_string(from_date)
    to_date_str = format_datetime_string(to_date)

    # Create task in manager
    task_id = task_manager.create_task(
        task_type=TaskType.DOWNLOAD,
        params={
            'source': request.source,
            'symbols': request.symbols,
            'timeframes': request.timeframes,
            'from_date': from_date_str,
            'to_date': to_date_str,
            'asset_type': request.asset_type,
        }
    )
    
    # Schedule background download
    background_tasks.add_task(
        _download_with_tracking,
        task_id=task_id,
        session=db,
        source=request.source,
        symbols=request.symbols,
        timeframes=request.timeframes,
        from_date=from_date,
        to_date=to_date,
        asset_type=request.asset_type,
    )
    
    return DownloadDataResponse(
        task_id=task_id,
        status="accepted",
        message=f"Download started for {len(request.symbols)} symbol(s) × {len(request.timeframes)} timeframe(s) from {request.source}",
        source=request.source,
        symbols=request.symbols,
        timeframes=request.timeframes,
        from_date=from_date_str,
        to_date=to_date_str,
    )


async def _download_with_tracking(
    task_id: str,
    session: AsyncSession,
    source: str,
    symbols: list[str],
    timeframes: list[str],
    from_date: datetime,
    to_date: datetime,
    asset_type: Optional[str] = None,
) -> None:
    """Run the download service while pushing status updates to ``task_manager``.

    Args:
        task_id: Identifier returned to the API client for polling.
        session: Async SQLAlchemy session scoped to the request lifecycle.
        source: External data provider (e.g., Binance, Yahoo Finance).
        symbols: Symbols or tickers being downloaded.
        timeframes: Resolution granularity for each symbol.
        from_date: Inclusive UTC start datetime.
        to_date: Exclusive UTC end datetime.
        asset_type: Optional instrument type hint for certain providers.

    Notes:
        Errors are caught and recorded on the task to avoid unhandled exceptions
        propagating back into FastAPI's background-task machinery.
    """
    try:
        # Update status to running
        task_manager.update_task(task_id, status=TaskStatus.RUNNING.value)
        task_manager.update_progress(task_id, progress_message="Initializing download...")
        
        # Perform the actual download via service
        result = await download_service.handle_data_download(
            session=session,
            source=source,
            symbols=symbols,
            timeframes=timeframes,
            from_date=from_date,
            to_date=to_date,
            task_id=task_id,
            asset_type=asset_type,
        )
        
        # Update status to completed with result
        task_manager.complete_task(task_id, result=result)
        task_manager.update_progress(task_id, progress_message="Download completed!")
        
    except Exception as e:
        # Update status to failed with error
        task_manager.fail_task(task_id, error_message=str(e))
        task_manager.update_progress(task_id, progress_message=f"Failed: {str(e)}")


@router.get("/status/{task_id}", response_model=DownloadStatusResponse)
async def get_download_status(task_id: str) -> DownloadStatusResponse:
    """Return the current state of a previously queued download task.

    Args:
        task_id: Identifier returned by ``POST /download/data``.

    Returns:
        DownloadStatusResponse: Includes progress text, counts, and any final result payload.

    Raises:
        HTTPException: If no task exists with the supplied identifier.
    """
    task = task_manager.get_task(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return DownloadStatusResponse(
        task_id=task["task_id"],
        status=task["status"],
        progress_message=task.get("progress_message"),
        rows_fetched=task.get("rows_fetched"),
        batches_completed=task.get("batches_completed"),
        error_message=task.get("error_message"),
        result=task.get("result"),
    )