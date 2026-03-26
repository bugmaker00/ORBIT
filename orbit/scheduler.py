"""Cron-style scheduler for recurring ORBIT tasks.

Changelog (release branch)
--------------------------
v0.2.0 – Added ``pause()`` and ``resume()`` for temporary suspension.
"""

import sched
import time
import threading
import logging
from typing import Callable, Optional

logger = logging.getLogger(__name__)

_DEFAULT_INTERVAL = 60  # seconds


class Scheduler:
    """Lightweight periodic-task runner built on :mod:`sched`."""

    def __init__(self) -> None:
        self._scheduler = sched.scheduler(time.monotonic, time.sleep)
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._paused = False
        # TODO: persist schedule state to disk so it survives process restarts

    def add_job(self, fn: Callable, interval: int = _DEFAULT_INTERVAL,
                label: str = "") -> None:
        """Schedule *fn* to run every *interval* seconds."""
        label = label or getattr(fn, "__name__", repr(fn))

        def _recurring() -> None:
            if not self._paused:
                fn()
            if self._running:
                self._scheduler.enter(interval, 1, _recurring)

        self._scheduler.enter(0, 1, _recurring)
        logger.debug("Scheduled job '%s' every %ds", label, interval)
        # TODO: support one-shot jobs with an explicit run-at datetime

    def pause(self) -> None:
        """Temporarily suppress job execution without stopping the scheduler."""
        self._paused = True

    def resume(self) -> None:
        """Resume job execution after a :meth:`pause`."""
        self._paused = False

    def start(self) -> None:
        """Start the scheduler in a background daemon thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._scheduler.run,
                                        daemon=True, name="orbit-scheduler")
        self._thread.start()
        logger.info("Scheduler started")

    def stop(self) -> None:
        """Signal the scheduler to stop after the current event."""
        self._running = False
        # TODO: implement graceful drain – wait for the in-flight job to finish
        logger.info("Scheduler stopped")
