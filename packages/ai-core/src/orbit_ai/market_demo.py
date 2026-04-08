from __future__ import annotations

import csv
import json
from pathlib import Path

from orbit_engine import extract_orbit, orbitize_prices

from .market_benchmarks import run_market_benchmark


def load_demo_market_dataset(base_path: Path) -> dict[str, list[float]]:
    dataset_path = base_path / "data" / "demo" / "demo_market_dataset.json"
    return json.loads(dataset_path.read_text(encoding="utf-8"))


def load_demo_prices(base_path: Path, symbol: str) -> list[float]:
    prices_path = base_path / "data" / "demo" / "market_prices.csv"
    prices: list[float] = []
    with prices_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if row["symbol"] == symbol:
                prices.append(float(row["price"]))
    return prices


def demo_pipeline_output(base_path: Path) -> str:
    sequence = [2, 3, 5, 8, 13, 4, 7, 11, 2, 3, 5, 8, 13, 4, 7, 11]
    extraction = extract_orbit(sequence)
    market_demo = orbitize_prices("ORB8", load_demo_prices(base_path, "ORB8")).model_dump()
    return (
        "=== sequence extraction demo ===\n"
        f"{extraction}\n\n"
        "=== market orbitize demo ===\n"
        f"{market_demo}\n"
    )


def demo_benchmark_summary(base_path: Path) -> dict[str, object]:
    return run_market_benchmark(load_demo_market_dataset(base_path)).model_dump(mode="json", exclude_none=True)
