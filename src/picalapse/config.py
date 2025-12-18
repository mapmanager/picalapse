# path: src/picalapse/config.py
from __future__ import annotations

import tomllib
from pathlib import Path

from pydantic import BaseModel, Field


class ServerConfig(BaseModel):
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8888)


class PathsConfig(BaseModel):
    output_dir: Path


class CaptureConfig(BaseModel):
    interval_sec: int = Field(gt=0)


class LoggingConfig(BaseModel):
    level: str = Field(default="INFO")
    library_levels: dict[str, str] = Field(default_factory=dict)

# main config
class PicalapseConfig(BaseModel):
    server: ServerConfig
    paths: PathsConfig
    capture: CaptureConfig
    logging: LoggingConfig = LoggingConfig()


def load_config(path: Path) -> PicalapseConfig:
    """Load and validate a picalapse TOML config file."""
    with path.open("rb") as f:
        data = tomllib.load(f)

    return PicalapseConfig.model_validate(data)
