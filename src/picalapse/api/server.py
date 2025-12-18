# path: src/picalapse/api/server.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import uvicorn

from picalapse.api.app import create_app
from picalapse.config import PicalapseConfig


@dataclass(frozen=True)
class ServerArgs:
    host: str
    port: int
    config_path: Path
    config: PicalapseConfig


def run_server(args: ServerArgs) -> None:
    """Run the API server."""
    # --- Step 1: validate runtime filesystem prerequisites ---
    output_dir: Path = args.config.paths.output_dir

    if not output_dir.exists():
        raise FileNotFoundError(
            f"Configured output_dir does not exist: {output_dir}\n"
            "Create it with:\n"
            f"  sudo mkdir -p {output_dir}\n"
            f"  sudo chown pi:pi {output_dir}\n"
            f"  sudo chmod 755 {output_dir}\n"
            "Then re-run:\n"
            "  uv run picalapse serve"
        )

    if not output_dir.is_dir():
        raise NotADirectoryError(f"Configured output_dir is not a directory: {output_dir}")

    # --- Step 2: start the API server ---
    app = create_app(args.config)
    # uvicorn.run(app, host=args.host, port=args.port, log_level="info")
    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
        log_level="info",
        workers=1,
    )
