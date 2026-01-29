"""Coverage for the status router endpoints."""

import httpx
import pytest
from fastapi import FastAPI

from api.routers import status
from services.task_manager import TaskStatus, TaskType


@pytest.fixture()
def status_app(task_manager_stub):
    """Create a FastAPI app that exposes the status router with stub tasks."""
    app = FastAPI()
    app.include_router(status.router, prefix="/api/status")
    return app


@pytest.fixture()
async def status_client(status_app: FastAPI):
    """Return an ``httpx`` client targeting the status router app."""
    transport = httpx.ASGITransport(app=status_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


@pytest.mark.anyio
async def test_tasks_overview_reports_server_status(status_client, task_manager_stub):
    """Ensure the overview endpoint mirrors server state and task listing."""
    task_id = task_manager_stub.create_task(TaskType.DOWNLOAD, params={"symbol": "BTC/USDT"})
    task_manager_stub.update_task(task_id, status=TaskStatus.RUNNING.value)

    response = await status_client.get("/api/status/tasks/overview")
    assert response.status_code == 200
    body = response.json()
    assert body["server_status"] == "downloading"
    assert any(task["task_id"] == task_id for task in body["tasks"])


@pytest.mark.anyio
async def test_task_detail_and_not_found(status_client, task_manager_stub):
    """Confirm task details are retrievable and missing IDs return 404."""
    task_id = task_manager_stub.create_task(TaskType.BACKTEST, params={"strategy": "SMA"})
    task_manager_stub.update_task(task_id, status=TaskStatus.RUNNING.value)

    detail = await status_client.get(f"/api/status/tasks/{task_id}")
    assert detail.status_code == 200
    assert detail.json()["task_id"] == task_id

    missing = await status_client.get("/api/status/tasks/missing")
    assert missing.status_code == 404


@pytest.mark.anyio
async def test_server_status_endpoint(status_client, task_manager_stub):
    """Validate the server status endpoint reflects aggregated task states."""
    task_id = task_manager_stub.create_task(TaskType.BACKTEST, params={})
    task_manager_stub.update_task(task_id, status=TaskStatus.RUNNING.value)

    response = await status_client.get("/api/status/server")
    assert response.status_code == 200
    assert response.json()["status"] == "backtesting"