# ORBIT 🛰️

**Orbital Runtime Blueprint & Integration Toolkit**

ORBIT is a lightweight Python framework for composing, scheduling, and
monitoring parallel task pipelines.  It is designed to be embedded in larger
systems that need structured concurrency without the overhead of a full
workflow engine.

---

## Features

| Feature | Status |
|---|---|
| Thread-based parallel task execution | ✅ stable |
| Cron-style recurring scheduler | ✅ stable |
| JSON + env-var config layering | ✅ stable (release branch) |
| Pause / resume scheduler | ✅ stable (release branch) |
| Per-task execution stats | ✅ stable (release branch) |
| Priority-queue task ordering | 🔜 planned |
| Structured telemetry events | 🔜 planned |
| Graceful scheduler drain | 🔜 planned |

---

## Quick Start

```bash
pip install orbit          # once published to PyPI
```

```python
from orbit import Engine, Task, Config

cfg = Config.from_file()   # reads orbit.json then applies ORBIT_* env vars

engine = Engine(max_workers=cfg.max_workers)
engine.register(Task("fetch", lambda: fetch_data()))
engine.register(Task("process", lambda: process_data()))

results = engine.run_all()
print(results)
```

---

## Project Layout

```
orbit/
├── __init__.py     – public API surface
├── core.py         – Engine + Task (parallel execution)
├── scheduler.py    – cron-style recurring scheduler
├── config.py       – JSON + env-var config loader
└── utils.py        – chunk_list, stable_hash, retry, env_flag helpers
tests/
└── test_core.py    – pytest smoke-tests
```

---

## Branch Strategy

| Branch    | Purpose |
|-----------|---------|
| `main`    | Latest development; may be unstable |
| `release` | Stabilised feature set; env-var config override, pause/resume scheduler, per-task stats |

---

## Open TODOs (`release` branch)

> Line numbers are extracted directly from the **`release`** branch source tree.
> Re-run `scripts/scan_todos.py` after any edit to keep this table current.

- [ ] **`orbit/config.py:26`** – validate `telemetry_endpoint` is a well-formed URL before use
- [ ] **`orbit/config.py:43`** – migrate legacy `'workers'` key to `'max_workers'` automatically
- [ ] **`orbit/config.py:60`** – also export `'extra'` keys with sanitised `ORBIT_` prefixed names
- [ ] **`orbit/core.py:27`** – add retry-count and back-off configuration per task
- [ ] **`orbit/core.py:48`** – replace bare list with a priority-queue (`heapq`) for O(log n) inserts
- [ ] **`orbit/core.py:70`** – emit structured telemetry events after each task finishes
- [ ] **`orbit/scheduler.py:27`** – persist schedule state to disk so it survives process restarts
- [ ] **`orbit/scheduler.py:42`** – support one-shot jobs with an explicit run-at datetime
- [ ] **`orbit/scheduler.py:65`** – implement graceful drain – wait for the in-flight job to finish
- [ ] **`orbit/utils.py:31`** – add a parameter to pad the final chunk to a fixed length
- [ ] **`orbit/utils.py:53`** – expose per-attempt hooks so callers can log or adjust delay
- [ ] **`orbit/utils.py:60`** – emit a deprecation warning when the legacy `ORBIT_FLAG_*` prefix is used
- [ ] **`tests/test_core.py:23`** – assert that the error is also logged at `ERROR` level
- [ ] **`tests/test_core.py:33`** – test that telemetry events are emitted for each task
---

## Running Tests

```bash
pytest tests/ -v
```

---

## Contributing

1. Fork the repo and create a feature branch from `main`.
2. Write or update tests for any changed behaviour.
3. Open a pull request targeting `main`; the CI suite must pass.
4. For release-branch fixes, cherry-pick from `main` after review.

---

## License

MIT © ORBIT Contributors
