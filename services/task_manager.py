# services/task_manager.py
"""
Unified task manager for all server background tasks.

Manages downloads, backtesting, and other async operations.
Provides server status overview: "normal", "downloading", "backtesting".
"""

from threading import Lock
from datetime import datetime, timezone
from typing import Any, Dict, Optional, TypedDict, cast
from enum import Enum
import uuid


class TaskType(str, Enum):
    """Types of tasks the server can run."""
    DOWNLOAD = "download"
    BACKTEST = "backtest"


class TaskStatus(str, Enum):
    """Individual task statuses."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ServerStatus(str, Enum):
    """Overall server activity status."""
    NORMAL = "normal"          # No active tasks
    DOWNLOADING = "downloading"  # At least one download running
    BACKTESTING = "backtesting"  # At least one backtest running (future use)


class TaskRecordRequired(TypedDict):
    """Required keys for every tracked task."""

    task_id: str
    type: str
    status: str
    created_at: str
    params: dict
    rows_fetched: int
    batches_completed: int


class TaskRecord(TaskRecordRequired, total=False):
    """Typed representation of a tracked task."""

    progress: Optional[float]
    progress_message: Optional[str]
    started_at: Optional[str]
    completed_at: Optional[str]
    result: Optional[dict]
    error_message: Optional[str]


class TaskManager:
    """
    Singleton manager for all server tasks.
    
    Thread-safe task registry with automatic server status calculation.
    """
    _instance = None
    _lock = Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        # Only initialize once
        if not hasattr(self, '_tasks'):
            self._tasks: Dict[str, TaskRecord] = {}
            self._tasks_lock = Lock()

    def create_task(
        self,
        task_type: TaskType,
        params: Optional[dict] = None,
    ) -> str:
        """Register a new task and return its UUID identifier.

        A fully populated task record is inserted into the shared registry with
        default progress counters and timestamps. The UUID return value becomes the
        correlation identifier passed through services, routers, and the GUI so every
        status poll can map back to this record.

        Args:
            task_type: Download, backtest, or future task category.
            params: Arbitrary metadata describing the requested work.

        Returns:
            str: Newly generated task ID used for tracking.
        """
        task_id = str(uuid.uuid4())
        with self._tasks_lock:
            self._tasks[task_id] = {
                'task_id': task_id,
                'type': task_type.value,
                'status': TaskStatus.PENDING.value,
                'progress': None,
                'progress_message': None,
                'created_at': datetime.now(timezone.utc).isoformat(),
                'started_at': None,
                'completed_at': None,
                'params': params or {},
                'result': None,
                'error_message': None,
                # Download-specific fields
                'rows_fetched': 0,
                'batches_completed': 0,
            }
        return task_id

    def update_task(self, task_id: str, **kwargs) -> None:
        """Update one or more attributes on a tracked task.

        The method guards access with the internal lock to prevent concurrent
        mutations from multiple worker coroutines. When the status flips to
        ``RUNNING`` it stamps ``started_at`` automatically so clients can calculate
        durations without worrying about race conditions.

        Args:
            task_id: Identifier returned by :meth:`create_task`.
            **kwargs: Arbitrary fields to update on the task record.

        Notes:
            Automatically sets ``started_at`` when transitioning to ``RUNNING``.
        """
        with self._tasks_lock:
            if task_id in self._tasks:
                task_record = self._tasks[task_id]
                # Auto-set started_at when transitioning to RUNNING
                if kwargs.get('status') == TaskStatus.RUNNING.value and not task_record.get('started_at'):
                    kwargs['started_at'] = datetime.now(timezone.utc).isoformat()

                dict_record = cast(Dict[str, Any], task_record)
                dict_record.update(kwargs)

    def update_progress(
        self,
        task_id: str,
        progress_message: Optional[str] = None,
        rows_fetched: Optional[int] = None,
        batches_completed: Optional[int] = None,
    ) -> None:
        """Record streaming progress information for a download task.

        Download jobs report intermediate milestones repeatedly, so this helper keeps
        the latest human-readable message and numeric counters in sync. The GUI polls
        only these values and therefore stays responsive without subscribing to
        provider-specific events.

        Args:
            task_id: Identifier returned by :meth:`create_task`.
            progress_message: Human-readable status text.
            rows_fetched: Optional cumulative row count fetched so far.
            batches_completed: Optional chunk count written so far.
        """
        with self._tasks_lock:
            if task_id not in self._tasks:
                return
            
            if progress_message is not None:
                self._tasks[task_id]['progress_message'] = progress_message
            
            if rows_fetched is not None:
                self._tasks[task_id]['rows_fetched'] = rows_fetched
            
            if batches_completed is not None:
                self._tasks[task_id]['batches_completed'] = batches_completed

    def complete_task(self, task_id: str, result: Optional[dict] = None) -> None:
        """Mark the given task as completed and persist optional results.

        In addition to flipping status and stamping ``completed_at``, this method
        stores any service-provided payload (such as download summaries). Clients can
        then fetch the task once to retrieve both the final status and structured
        result blob.

        Args:
            task_id: Identifier returned by :meth:`create_task`.
            result: Optional completion payload to store.
        """
        with self._tasks_lock:
            if task_id in self._tasks:
                self._tasks[task_id]['status'] = TaskStatus.COMPLETED.value
                self._tasks[task_id]['completed_at'] = datetime.now(timezone.utc).isoformat()
                if result:
                    self._tasks[task_id]['result'] = result

    def fail_task(self, task_id: str, error_message: Optional[str] = None) -> None:
        """Mark the given task as failed and log an optional error message.

        Failures are timestamped the same as completions, but also capture the
        human-readable error that can be bubbled up through REST responses and GUI
        alerts.

        Args:
            task_id: Identifier returned by :meth:`create_task`.
            error_message: Optional error description surfaced to clients.
        """
        with self._tasks_lock:
            if task_id in self._tasks:
                self._tasks[task_id]['status'] = TaskStatus.FAILED.value
                self._tasks[task_id]['completed_at'] = datetime.now(timezone.utc).isoformat()
                if error_message:
                    self._tasks[task_id]['error_message'] = error_message

    def _derive_server_status_locked(self) -> str:
        """Determine aggregate server status. Caller must hold ``_tasks_lock``."""

        has_running_backtest = False
        has_running_download = False

        for task in self._tasks.values():
            if task['status'] in [TaskStatus.PENDING.value, TaskStatus.RUNNING.value]:
                if task['type'] == TaskType.BACKTEST.value:
                    has_running_backtest = True
                elif task['type'] == TaskType.DOWNLOAD.value:
                    has_running_download = True

        if has_running_backtest:
            return ServerStatus.BACKTESTING.value
        if has_running_download:
            return ServerStatus.DOWNLOADING.value
        return ServerStatus.NORMAL.value

    def get_server_status(self) -> str:
        """Calculate overall server status based on currently running tasks.

        Returns:
            str: ``"backtesting"``, ``"downloading"``, or ``"normal"``.
        """
        with self._tasks_lock:
            return self._derive_server_status_locked()

    def get_overview(self) -> dict:
        """Return a snapshot of the server status and every tracked task.

        This endpoint powers the ``/status`` API by combining the aggregate server
        state with the latest copy of all task records. Copies are returned rather
        than references so external consumers cannot mutate the internal registry.

        Returns:
            dict: Includes ``server_status`` plus a shallow copy of each task record.
        """
        with self._tasks_lock:
            server_status = self._derive_server_status_locked()
            tasks_snapshot = [task.copy() for task in self._tasks.values()]

        return {
            'server_status': server_status,
            'tasks': tasks_snapshot,
        }

    def get_task(self, task_id: str) -> Optional[TaskRecord]:
        """Return the tracked task record or None if it does not exist."""
        with self._tasks_lock:
            return self._tasks.get(task_id)

    def cleanup_old_tasks(self, max_age_hours: int = 24) -> None:
        """Prune completed or failed tasks older than ``max_age_hours``.

        This keeps the in-memory registry from growing without bound while ensuring
        recent history is still available for GUI inspection. The routine scans the
        list under lock, collects stale IDs, and deletes them in a second pass to
        avoid mutating the dictionary during iteration.

        Args:
            max_age_hours: Age threshold beyond which tasks are deleted.
        """
        with self._tasks_lock:
            now = datetime.now(timezone.utc)
            to_remove = []
            
            for task_id, task in self._tasks.items():
                completed_at = task.get('completed_at')
                if completed_at:
                    completed = datetime.fromisoformat(completed_at)
                    age_hours = (now - completed).total_seconds() / 3600
                    if age_hours > max_age_hours:
                        to_remove.append(task_id)
            
            for task_id in to_remove:
                del self._tasks[task_id]


# Singleton instance
task_manager = TaskManager()
