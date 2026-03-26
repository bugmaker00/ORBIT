"""Miscellaneous utility helpers for ORBIT.

Changelog (release branch)
--------------------------
v0.2.0 – Added ``timed`` decorator for lightweight performance instrumentation.
"""

import functools
import hashlib
import logging
import os
import time
from typing import Any, Callable, Iterator

logger = logging.getLogger(__name__)


def timed(fn: Callable) -> Callable:
    """Decorator that logs the wall-clock duration of *fn*."""
    @functools.wraps(fn)
    def _wrapper(*args, **kwargs):
        t0 = time.monotonic()
        result = fn(*args, **kwargs)
        logger.debug("%s took %.3fs", fn.__name__, time.monotonic() - t0)
        return result
    return _wrapper


def chunk_list(lst: list, size: int) -> Iterator[list]:
    """Yield successive *size*-length chunks from *lst*."""
    # TODO: add a parameter to pad the final chunk to a fixed length
    for i in range(0, len(lst), size):
        yield lst[i : i + size]


def stable_hash(obj: Any) -> str:
    """Return a stable SHA-256 hex-digest for a JSON-serialisable object."""
    import json
    raw = json.dumps(obj, sort_keys=True, default=str).encode()
    return hashlib.sha256(raw).hexdigest()


def retry(fn, attempts: int = 3, delay: float = 1.0):
    """Call *fn* up to *attempts* times, sleeping *delay* seconds between tries."""
    last_exc: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            if attempt < attempts:
                time.sleep(delay)
    # TODO: expose per-attempt hooks so callers can log or adjust delay
    raise last_exc  # type: ignore[misc]


def env_flag(name: str, default: bool = False) -> bool:
    """Read a boolean environment variable (1/true/yes → True)."""
    val = os.environ.get(name, "").lower()
    # TODO: emit a deprecation warning when the legacy 'ORBIT_FLAG_*' prefix is used
    return val in {"1", "true", "yes"}
