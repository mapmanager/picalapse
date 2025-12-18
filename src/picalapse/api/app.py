# path: src/picalapse/api/app.py
from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import FastAPI

from picalapse.capture_worker import CaptureStatus, start_capture_worker
from picalapse.config import PicalapseConfig


def create_app(config: PicalapseConfig) -> FastAPI:
    app = FastAPI()

    capture_status = CaptureStatus()
    state = {"stop_event": None, "thread": None}

    @app.on_event("startup")
    def _startup() -> None:
        stop_event, thread = start_capture_worker(config, capture_status)
        state["stop_event"] = stop_event
        state["thread"] = thread

    @app.on_event("shutdown")
    def _shutdown() -> None:
        stop_event = state.get("stop_event")
        if stop_event is not None:
            stop_event.set()

    seq = {"n": 0}

    @app.get("/status")
    def get_status() -> dict[str, Any]:

        # debugging workers
        thread = state.get("thread")
        thread_alive = bool(thread and thread.is_alive())


        seq["n"] += 1
        return {
            "seq": seq["n"],
            "server_time_local": datetime.now().isoformat(timespec="milliseconds"),
            "state": "RUNNING",
            "last_path": str(capture_status.last_path) if capture_status.last_path else None,
            "last_time_local": capture_status.last_time_local,
            "last_error": capture_status.last_error,
            
            "thread_alive": thread_alive,
            "last_attempt_path": str(capture_status.last_attempt_path) if capture_status.last_attempt_path else None,
            "last_attempt_time_local": capture_status.last_attempt_time_local,

        }

    return app
