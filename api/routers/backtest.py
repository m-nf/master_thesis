"""Backtest API endpoints for running strategies asynchronously."""

from datetime import datetime
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from api.models import BacktestRunRequest, BacktestRunResponse, BacktestStatusResponse
from db.database import get_db
from services import backtest_service
from services.task_manager import task_manager, TaskStatus, TaskType
from utils.datetime_utils import format_datetime_string, parse_datetime_string

router = APIRouter()


@router.post("/run", status_code=202, response_model=BacktestRunResponse)
async def run_backtest(
    request: BacktestRunRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> BacktestRunResponse:
    """Queue a backtest execution and return metadata for client polling.

    Args:
        request: Validated payload describing source data, strategy, and date span.
        background_tasks: FastAPI background scheduler used to spawn the worker.
        db: Async SQLAlchemy session injected per request.

    Returns:
        BacktestRunResponse: Contains the queued task ID and normalized parameters for UI display.

    Notes:
        The heavy computation runs asynchronously; callers must poll ``/backtest/status/{task_id}``
        to obtain final results or errors.
    """
    from_date: datetime = parse_datetime_string(request.from_date)
    to_date: datetime = parse_datetime_string(request.to_date)

    task_id = task_manager.create_task(
        task_type=TaskType.BACKTEST,
        params={
            "source": request.source,
            "symbols": request.symbols,
            "timeframes": request.timeframes,
            "from_date": format_datetime_string(from_date),
            "to_date": format_datetime_string(to_date),
            "strategy": request.strategy,
            "asset_type": request.asset_type,
        },
    )

    background_tasks.add_task(
        _run_backtest_with_tracking,
        task_id=task_id,
        session=db,
        request=request,
        from_date=from_date,
        to_date=to_date,
    )

    return BacktestRunResponse(
        task_id=task_id,
        status="accepted",
        message=(
            f"Backtest started for {len(request.symbols)} symbol(s) × "
            f"{len(request.timeframes)} timeframe(s) using {request.strategy}."
        ),
        strategy=request.strategy,
        symbols=request.symbols,
        timeframes=request.timeframes,
        from_date=format_datetime_string(from_date),
        to_date=format_datetime_string(to_date),
    )


async def _run_backtest_with_tracking(
    *,
    task_id: str,
    session: AsyncSession,
    request: BacktestRunRequest,
    from_date: datetime,
    to_date: datetime,
) -> None:
    """Execute the backtest service while streaming progress updates to ``task_manager``.

    Args:
        task_id: Identifier returned to the client for tracking.
        session: Async SQLAlchemy session associated with the request.
        request: Original validated payload (used for strategy and parameter data).
        from_date: Inclusive UTC start datetime derived from the payload.
        to_date: Exclusive UTC end datetime derived from the payload.

    Raises:
        Exception: Propagates any unexpected service failure after marking the task as failed.

    Notes:
        The wrapper ensures both success and failure paths annotate the task with user-friendly
        progress messages before exiting.
    """
    try:
        task_manager.update_task(task_id, status=TaskStatus.RUNNING.value)
        task_manager.update_progress(task_id, progress_message="Initializing backtest...")

        result = await backtest_service.run_backtests(
            session=session,
            task_id=task_id,
            source=request.source,
            symbols=request.symbols,
            timeframes=request.timeframes,
            from_date=from_date,
            to_date=to_date,
            strategy=request.strategy,
            strat_params=request.strat_params,
            asset_type=request.asset_type,
        )

        task_manager.complete_task(task_id, result=result)
        task_manager.update_progress(task_id, progress_message="Backtest completed!")

    except Exception as exc:
        task_manager.fail_task(task_id, error_message=str(exc))
        task_manager.update_progress(task_id, progress_message=f"Failed: {exc}")
        raise


@router.get("/status/{task_id}", response_model=BacktestStatusResponse)
async def get_backtest_status(task_id: str) -> BacktestStatusResponse:
    """Return the current status of a previously scheduled backtest task.

    Args:
        task_id: Identifier originally returned by ``POST /backtest/run``.

    Returns:
        BacktestStatusResponse: Includes task status, latest progress text, and result payload.

    Raises:
        HTTPException: If no task with the provided ID exists.
    """
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return BacktestStatusResponse(
        task_id=task["task_id"],
        status=task["status"],
        progress_message=task.get("progress_message"),
        error_message=task.get("error_message"),
        result=task.get("result"),
    )
