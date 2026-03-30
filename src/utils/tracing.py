"""
Lightweight structured tracing for request, workflow, and database events.
"""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, Optional


class TraceLogger:
    """Append JSONL trace events to a local log file."""

    def __init__(self, log_file: str = "logs/traces.jsonl"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def create_trace_id(self) -> str:
        return uuid.uuid4().hex

    def log_event(self, event_type: str, **fields: Any) -> None:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            **fields,
        }
        with self._lock:
            with open(self.log_file, "a", encoding="utf-8") as handle:
                handle.write(json.dumps(payload, default=str) + "\n")

    @contextmanager
    def span(self, event_type: str, **fields: Any) -> Iterator[Dict[str, Any]]:
        started_at = time.perf_counter()
        self.log_event(f"{event_type}.start", **fields)
        span_data = {"started_at": started_at, **fields}
        try:
            yield span_data
        except Exception as exc:
            self.log_event(
                f"{event_type}.error",
                duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                error=str(exc),
                **fields,
            )
            raise
        else:
            self.log_event(
                f"{event_type}.complete",
                duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                **fields,
            )


trace_logger = TraceLogger()

