from __future__ import annotations

import json
from pathlib import Path

from orbit_ai import demo_benchmark_summary


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    summary = demo_benchmark_summary(root)
    output = json.dumps(summary, indent=2)
    print(output)
    artifact_dir = root / "data" / "artifacts" / "demo"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    (artifact_dir / "demo_benchmark_summary.json").write_text(f"{output}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
