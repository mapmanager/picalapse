# path: src/picalapse/cli/main.py
from __future__ import annotations

import argparse
import logging
from pathlib import Path
import socket

from picalapse.api.server import ServerArgs, run_server
from picalapse.config import load_config
from picalapse.logging_setup import configure_logging

logger = logging.getLogger(__name__)


def guess_lan_ip() -> str:
    """Best-effort LAN IP for showing a usable URL to another machine on the network."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Doesn't have to be reachable; no packets are actually sent.
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        return ip
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

def build_parser() -> argparse.ArgumentParser:
    """Build the top-level argument parser for the picalapse CLI."""
    p = argparse.ArgumentParser(prog="picalapse", description="Picalapse camera controller")
    sub = p.add_subparsers(dest="cmd", required=True)

    serve = sub.add_parser("serve", help="Run the Picalapse API server")
    serve.add_argument("--host", default="0.0.0.0", help="Bind host (default: 0.0.0.0)")
    serve.add_argument("--port", type=int, default=8888, help="Bind port (default: 8888)")
    serve.add_argument(
        "--config",
        type=Path,
        default=Path("./picalapse.toml"),
        help="Path to TOML config (default: ./picalapse.toml)",
    )

    return p


def main(argv: list[str] | None = None) -> int:
    """Entry point for the `picalapse` command."""
    # configure_logging()
    # configure_logging(level=config.logging.level)

    parser = build_parser()
    ns = parser.parse_args(argv)

    if ns.cmd == "serve":
        config_path = Path(ns.config)

        if not config_path.exists():
            parser.error(
                f"Config file not found: {config_path}\n"
                "Copy config/picalapse.example.toml to ./picalapse.toml and edit it."
            )

        # Load config first (no logging yet)
        config = load_config(config_path)

        # Configure logging from config
        configure_logging(
            level=config.logging.level,
            library_levels=config.logging.library_levels,
        )
        logger = logging.getLogger(__name__)

        # Startup feedback
        logger.info("Loading config: %s", config_path)
        logger.info("Config validated successfully")
        logger.info("Configured output_dir: %s", config.paths.output_dir)

        lan_ip = guess_lan_ip()
        port = config.server.port

        logger.info("Starting server bind: %s:%s", config.server.host, port)
        logger.info("Open from another machine: http://%s:%s", lan_ip, port)
        logger.info("API docs: http://%s:%s/docs", lan_ip, port)


        args = ServerArgs(
            host=config.server.host,
            port=config.server.port,
            config_path=config_path,
            config=config,
        )

        run_server(args)
        return 0
        
    parser.error(f"Unknown command: {ns.cmd}")
    return 2
