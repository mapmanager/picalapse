# path: src/picalapse/capture_worker.py
from __future__ import annotations

import logging
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from picalapse.camera import Camera
from picalapse.config import PicalapseConfig

logger = logging.getLogger(__name__)


@dataclass
class CaptureStatus:
    last_path: Optional[Path] = None
    last_time_local: Optional[str] = None
    last_error: Optional[str] = None

    last_attempt_path: Optional[Path] = None
    last_attempt_time_local: Optional[str] = None

def _build_output_path(output_root: Path, now: float) -> Path:
    """Return output path: output_root/YYYYMMDD/YYYYMMDD-HHMMSS.mmm.jpg"""
    day = time.strftime("%Y%m%d", time.localtime(now))
    day_dir = output_root / day

    ms = int((now - int(now)) * 1000)
    ts = time.strftime("%Y%m%d-%H%M%S", time.localtime(now))
    filename = f"{ts}.{ms:03d}.jpg"

    return day_dir / filename


def start_capture_worker(config: PicalapseConfig, status: CaptureStatus) -> tuple[threading.Event, threading.Thread]:
    stop_event = threading.Event()

    def _loop() -> None:
        interval = float(config.capture.interval_sec)
        output_root: Path = config.paths.output_dir

        try:
            cam = Camera()
        except Exception as e:
            status.last_error = f"Camera init failed: {e!r}"
            logger.exception("Camera init failed")
            return

        try:
            cam.start()
            logger.info("Capture worker started (interval_sec=%s, output_dir=%s)", interval, output_root)

            while not stop_event.is_set():
                now = time.time()
                path = _build_output_path(output_root, now)

                try:
                    logger.info(f"Attempt capture -> {path}")
                    cam.capture_jpeg(path)
                    status.last_path = path
                    status.last_time_local = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))
                    status.last_error = None
                    logger.info(f"Captured {path}")
                except OSError as e:
                    status.last_error = f"Capture IO failed: {e!r}"
                    logger.error("Capture IO failed: %r", e)
                except RuntimeError as e:
                    status.last_error = f"Capture camera failed: {e!r}"
                    logger.error("Capture camera failed: %r", e)

                # Responsive sleep
                remaining = interval
                while remaining > 0 and not stop_event.is_set():
                    step = min(0.25, remaining)
                    time.sleep(step)
                    remaining -= step

        finally:
            try:
                cam.close()
            finally:
                logger.info("Capture worker stopped")

    t = threading.Thread(target=_loop, name="picalapse-capture-worker", daemon=True)
    t.start()
    return stop_event, t
