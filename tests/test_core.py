"""Basic smoke-tests for orbit.core (release branch)."""

import pytest
from orbit.core import Engine, Task


def test_task_runs_successfully():
    task = Task("add", lambda: 1 + 1)
    task.run()
    assert task.result == 2
    assert task.error is None
    assert task._duration > 0


def test_task_captures_exception():
    def boom():
        raise ValueError("boom")

    task = Task("boom", boom)
    task.run()
    assert task.error is not None
    assert isinstance(task.error, ValueError)
    # TODO: assert that the error is also logged at ERROR level


def test_engine_run_all_returns_results():
    engine = Engine(max_workers=2)
    engine.register(Task("t1", lambda: "hello"))
    engine.register(Task("t2", lambda: 42))
    results = engine.run_all()
    assert results["t1"] == "hello"
    assert results["t2"] == 42
    # TODO: test that telemetry events are emitted for each task


def test_engine_stats():
    engine = Engine(max_workers=2)
    engine.register(Task("t1", lambda: "hello"))
    engine.run_all()
    stats = engine.get_stats()
    assert "t1" in stats
    assert stats["t1"] >= 0


def test_engine_clear():
    engine = Engine()
    engine.register(Task("x", lambda: None))
    engine.clear()
    results = engine.run_all()
    assert results == {}
