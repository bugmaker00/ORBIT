"""Core engine for ORBIT task orchestration."""

import logging
import threading
from typing import Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


class Task:
    """Represents a single executable unit of work."""

    def __init__(self, name: str, fn: Callable, priority: int = 0) -> None:
        self.name = name
        self.fn = fn
        self.priority = priority
        self.result = None
        self.error: Optional[Exception] = None
        # TODO: add retry-count and back-off configuration per task

    def run(self) -> None:
        """Execute the task and capture any exception."""
        try:
            self.result = self.fn()
        except Exception as exc:  # noqa: BLE001
            self.error = exc
            logger.error("Task %s failed: %s", self.name, exc)


class Engine:
    """Orchestrates task scheduling and parallel execution."""

    def __init__(self, max_workers: int = 4) -> None:
        self.max_workers = max_workers
        self._tasks: List[Task] = []
        self._lock = threading.Lock()
        # TODO: replace bare list with a priority-queue (heapq) for O(log n) inserts

    def register(self, task: Task) -> None:
        """Register a task with the engine."""
        with self._lock:
            self._tasks.append(task)

    def run_all(self) -> Dict[str, object]:
        """Run every registered task and return a name→result mapping."""
        threads = []
        for task in self._tasks:
            t = threading.Thread(target=task.run, name=task.name)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        # TODO: emit structured telemetry events after each task finishes
        return {task.name: task.result for task in self._tasks}

    def clear(self) -> None:
        """Remove all registered tasks."""
        with self._lock:
            self._tasks.clear()
