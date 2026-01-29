# api/routers/status.py
"""
Server status and task monitoring endpoints.

Provides overview of all running tasks and overall server status
(normal, downloading, backtesting).
"""

from fastapi import APIRouter, HTTPException
from services.task_manager import task_manager

router = APIRouter()

@router.get("/tasks/overview")
def get_tasks_overview() -> dict:
    """Return a snapshot of server status along with every tracked task.

    Returns:
        dict: Includes ``server_status`` plus serialized task entries maintained by ``task_manager``.
    """
    return task_manager.get_overview()

@router.get("/tasks/{task_id}")
def get_task_detail(task_id: str) -> dict:
    """Return the latest details for a single tracked task.

    Args:
        task_id: Identifier returned when the task was created.

    Returns:
        dict: Raw task metadata including status, progress text, and result payload.

    Raises:
        HTTPException: If no task exists with the supplied identifier.
    """
    task = task_manager.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.get("/server")
def get_server_status() -> dict:
    """Return only the aggregate server status without task listings.

    Returns:
        dict: Contains a single ``status`` key summarizing the server's workload category.
    """
    return {"status": task_manager.get_server_status()}
