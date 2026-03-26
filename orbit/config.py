"""Runtime configuration loader for ORBIT."""

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

_DEFAULT_CONFIG_PATH = Path("orbit.json")


@dataclass
class Config:
    """Holds all ORBIT runtime parameters."""

    max_workers: int = 4
    log_level: str = "INFO"
    telemetry_endpoint: Optional[str] = None
    retry_limit: int = 3
    extra: Dict[str, Any] = field(default_factory=dict)
    # TODO: validate telemetry_endpoint is a well-formed URL before use

    @classmethod
    def from_file(cls, path: Path = _DEFAULT_CONFIG_PATH) -> "Config":
        """Load config from a JSON file; falls back to defaults if absent."""
        if not path.exists():
            return cls()
        with path.open() as fh:
            raw = json.load(fh)
        # TODO: migrate legacy 'workers' key to 'max_workers' automatically
        return cls(
            max_workers=raw.get("max_workers", 4),
            log_level=raw.get("log_level", "INFO"),
            telemetry_endpoint=raw.get("telemetry_endpoint"),
            retry_limit=raw.get("retry_limit", 3),
            extra={k: v for k, v in raw.items()
                   if k not in {"max_workers", "log_level",
                                "telemetry_endpoint", "retry_limit"}},
        )

    def to_env(self) -> None:
        """Export config values as environment variables (ORBIT_ prefix)."""
        os.environ["ORBIT_MAX_WORKERS"] = str(self.max_workers)
        os.environ["ORBIT_LOG_LEVEL"] = self.log_level
        if self.telemetry_endpoint:
            os.environ["ORBIT_TELEMETRY_ENDPOINT"] = self.telemetry_endpoint
        # TODO: also export 'extra' keys with sanitised ORBIT_ prefixed names
