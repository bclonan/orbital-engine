from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _split_csv(value: str | None, default: list[str]) -> list[str]:
    if value is None:
        return default
    parsed = [item.strip() for item in value.split(",") if item.strip()]
    return parsed or default


@dataclass(frozen=True)
class RuntimeConfig:
    base_path: Path
    api_title: str
    api_version: str
    api_description: str
    cors_origins: list[str]
    default_dataset: str
    markets_dataset: str


@lru_cache(maxsize=1)
def get_config() -> RuntimeConfig:
    base_path = Path(os.getenv("ORBIT_BASE_PATH", Path(__file__).resolve().parents[4]))
    return RuntimeConfig(
        base_path=base_path,
        api_title="Orbit-AI Engine API",
        api_version="0.1.0",
        api_description="Adapter-driven orbit extraction, retrieval, anomaly, and reconstruction runtime.",
        cors_origins=_split_csv(
            os.getenv("ORBIT_API_CORS_ORIGINS"),
            ["http://127.0.0.1:5173", "http://localhost:5173"],
        ),
        default_dataset=os.getenv("ORBIT_DEFAULT_DATASET", "reference-orbit-sequences"),
        markets_dataset=os.getenv("ORBIT_MARKETS_DATASET", "market-regime-traces"),
    )
