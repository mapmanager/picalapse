# path: src/picalapse/camera.py
from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

try:
    from picamera2 import Picamera2
except Exception as e:  # pragma: no cover
    Picamera2 = None  # type: ignore
    _IMPORT_ERR = e
else:
    _IMPORT_ERR = None


class Camera:
    """Tiny Picamera2 wrapper for still JPEG capture."""

    def __init__(self) -> None:
        if Picamera2 is None:
            raise RuntimeError(f"Picamera2 import failed: {_IMPORT_ERR}")

        self._cam = Picamera2()
        self._started = False

    def start(self) -> None:
        if self._started:
            return
        # Minimal still config. We can expand later (resolution, controls, etc.)
        cfg = self._cam.create_still_configuration()
        self._cam.configure(cfg)
        self._cam.start()
        self._started = True
        logger.info("Camera started")

    def close(self) -> None:
        if self._cam is not None and self._started:
            try:
                self._cam.stop()
            except Exception:
                logger.exception("Camera stop failed")
        self._started = False
        logger.info("Camera closed")

    def capture_jpeg(self, path: Path) -> None:
        """Capture a JPEG to `path`."""
        if not self._started:
            self.start()
        path.parent.mkdir(parents=True, exist_ok=True)
        # Picamera2 can write directly to a filename.
        self._cam.capture_file(str(path))
