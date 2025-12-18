# path: tests/test_config.py
from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from picalapse.config import load_config


def write(tmp_path: Path, name: str, text: str) -> Path:
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def test_load_config_valid(tmp_path: Path) -> None:
    cfg_path = write(
        tmp_path,
        "picalapse.toml",
        """\
[server]
host = "0.0.0.0"
port = 8888

[paths]
output_dir = "/media/picalapse-data"

[capture]
interval_sec = 5
""",
    )

    cfg = load_config(cfg_path)
    assert cfg.server.host == "0.0.0.0"
    assert cfg.server.port == 8888
    assert str(cfg.paths.output_dir) == "/media/picalapse-data"
    assert cfg.capture.interval_sec == 5


def test_load_config_missing_paths_fails(tmp_path: Path) -> None:
    cfg_path = write(
        tmp_path,
        "picalapse.toml",
        """\
[server]
host = "0.0.0.0"
port = 8888

[capture]
interval_sec = 5
""",
    )

    with pytest.raises(ValidationError):
        load_config(cfg_path)


def test_load_config_invalid_interval_fails(tmp_path: Path) -> None:
    cfg_path = write(
        tmp_path,
        "picalapse.toml",
        """\
[server]
host = "0.0.0.0"
port = 8888

[paths]
output_dir = "/media/picalapse-data"

[capture]
interval_sec = 0
""",
    )

    with pytest.raises(ValidationError):
        load_config(cfg_path)
