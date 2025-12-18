# path: src/picalapse/logging_setup.py
from __future__ import annotations

import logging
from collections.abc import Mapping


def configure_logging(
    *,
    level: str = "INFO",
    library_levels: Mapping[str, str] | None = None,
) -> None:
    """Configure logging for console/journald output.

    Args:
        level: Root logging level (e.g. "DEBUG", "INFO")
        library_levels: Optional per-logger overrides, e.g. {"picamera2": "WARNING"}
    """
    numeric_level = logging.getLevelName(level.upper())

    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    if library_levels:
        for name, lvl in library_levels.items():
            logging.getLogger(name).setLevel(lvl.upper())
