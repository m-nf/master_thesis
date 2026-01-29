"""Shared pytest fixtures for async database access and service stubs."""

import asyncio
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Deque, Dict, Iterator, List, Optional

import pytest
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import StaticPool

# Ensure project root is importable in tests
ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from db.models import Base
from services.task_manager import TaskStatus, TaskType


def pytest_configure(config: pytest.Config) -> None:
    """Register the ``asyncio`` marker so pytest stops warning about it."""

    config.addinivalue_line(
        "markers",
        "asyncio: run the marked test inside an AnyIO-managed asyncio loop",
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Map ``@pytest.mark.asyncio`` tests to AnyIO so async fixtures are supported."""

    for item in items:
        if "asyncio" in item.keywords and "anyio" not in item.keywords:
            item.add_marker(pytest.mark.anyio)


@pytest.fixture()
def anyio_backend() -> str:
    """Force AnyIO tests to run using the asyncio backend only."""

    return "asyncio"


@pytest.fixture(scope="session")
def event_loop():
    """Create a dedicated asyncio event loop for the test session."""

    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def async_engine(event_loop: asyncio.AbstractEventLoop) -> Iterator[AsyncEngine]:
    """Provide an in-memory SQLite engine for tests."""

    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        future=True,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    async def _prepare() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    event_loop.run_until_complete(_prepare())
    yield engine
    event_loop.run_until_complete(engine.dispose())


@pytest.fixture()
def db_session(
    async_engine: AsyncEngine,
    event_loop: asyncio.AbstractEventLoop,
) -> Iterator[AsyncSession]:
    """Yield a fresh AsyncSession per test and roll back afterwards."""

    session_factory = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    session_cm = session_factory()
    session = event_loop.run_until_complete(session_cm.__aenter__())
    try:
        yield session
    finally:
        event_loop.run_until_complete(session.rollback())
        event_loop.run_until_complete(session_cm.__aexit__(None, None, None))


@pytest.fixture()
def parquet_dir(tmp_path):
    """Temporary directory for Parquet outputs used during tests."""

    data_dir = tmp_path / "parquet_store"
    data_dir.mkdir()
    return data_dir


@dataclass
class TaskUpdate:
    message: Optional[str]
    rows: Optional[int]
    batches: Optional[int]


class TaskManagerStub:
    """Lightweight drop-in replacement for the global task manager."""

    def __init__(self) -> None:
        self.updates: List[TaskUpdate] = []
        self.tasks: dict[str, dict] = {}
        self._counter = 0

    def update_progress(
        self,
        task_id: str,
        progress_message: Optional[str] = None,
        rows_fetched: Optional[int] = None,
        batches_completed: Optional[int] = None,
    ) -> None:
        self.updates.append(
            TaskUpdate(progress_message, rows_fetched, batches_completed)
        )
        task = self.tasks.get(task_id)
        if task:
            if progress_message is not None:
                task["progress_message"] = progress_message
            if rows_fetched is not None:
                task["rows_fetched"] = rows_fetched
            if batches_completed is not None:
                task["batches_completed"] = batches_completed

    def update_task(self, task_id: str, **kwargs: Any) -> None:  # pragma: no cover - optional
        self.updates.append(TaskUpdate("update_task", None, None))
        task = self.tasks.get(task_id)
        if task:
            task.update(kwargs)

    def create_task(self, task_type: TaskType, params: Optional[dict] = None) -> str:
        self._counter += 1
        task_id = f"task-{self._counter}"
        self.tasks[task_id] = {
            "task_id": task_id,
            "type": task_type.value,
            "status": TaskStatus.PENDING.value,
            "progress_message": None,
            "rows_fetched": 0,
            "batches_completed": 0,
            "params": params or {},
            "result": None,
            "error_message": None,
        }
        return task_id

    def complete_task(self, task_id: str, result: Optional[dict] = None) -> None:
        task = self.tasks.get(task_id)
        if task:
            task["status"] = TaskStatus.COMPLETED.value
            task["result"] = result

    def fail_task(self, task_id: str, error_message: Optional[str] = None) -> None:
        task = self.tasks.get(task_id)
        if task:
            task["status"] = TaskStatus.FAILED.value
            task["error_message"] = error_message

    def get_task(self, task_id: str) -> Optional[dict]:
        return self.tasks.get(task_id)

    def _derive_server_status(self) -> str:
        has_backtest = False
        has_download = False
        for task in self.tasks.values():
            if task["status"] in {TaskStatus.PENDING.value, TaskStatus.RUNNING.value}:
                if task["type"] == TaskType.BACKTEST.value:
                    has_backtest = True
                elif task["type"] == TaskType.DOWNLOAD.value:
                    has_download = True
        if has_backtest:
            return "backtesting"
        if has_download:
            return "downloading"
        return "normal"

    def get_server_status(self) -> str:
        return self._derive_server_status()

    def get_overview(self) -> dict:
        return {
            "server_status": self._derive_server_status(),
            "tasks": [task.copy() for task in self.tasks.values()],
        }


@pytest.fixture()
def task_manager_stub(monkeypatch) -> TaskManagerStub:
    """Patch ``services.task_manager.task_manager`` with a stub for assertions."""

    from services import task_manager as task_manager_module
    from api.routers import backtest as backtest_router
    from api.routers import download as download_router
    from api.routers import status as status_router

    stub = TaskManagerStub()
    monkeypatch.setattr(task_manager_module, "task_manager", stub)
    monkeypatch.setattr(download_router, "task_manager", stub)
    monkeypatch.setattr(backtest_router, "task_manager", stub)
    monkeypatch.setattr(status_router, "task_manager", stub)
    return stub


class FakeCCXTExchange:
    """Minimal async CCXT-like exchange for deterministic fetchOHLCV tests."""

    def __init__(self, batches: List[List[List[float]]]):
        self._batches: Deque[List[List[float]]] = deque(batches)
        self.enableRateLimit = True

    async def load_markets(self) -> None:
        return None

    async def fetchOHLCV(
        self,
        symbol: str,
        timeframe: str,
        *,
        since: Optional[int] = None,
        limit: Optional[int] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> List[List[float]]:
        try:
            return self._batches.popleft()
        except IndexError:
            return []


@pytest.fixture()
def ccxt_exchange_factory(monkeypatch) -> Callable[[List[List[List[float]]]], FakeCCXTExchange]:
    """Factory fixture to replace CCXT exchange classes with ``FakeCCXTExchange``."""

    created: List[FakeCCXTExchange] = []

    def factory(batches: List[List[List[float]]]) -> FakeCCXTExchange:
        fake_exchange = FakeCCXTExchange(batches)
        created.append(fake_exchange)
        return fake_exchange

    return factory
