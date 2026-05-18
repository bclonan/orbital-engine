$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"
$env:PYTHONPATH = "apps/api/src;packages/contracts/src;packages/orbit-engine/src;packages/ai-core/src"

Set-Location "$PSScriptRoot\.."

@'
from pathlib import Path

from orbit_api.application.runtime import build_runtime
from orbit_contracts import DatasetPayload

base_path = Path.cwd()
runtime = build_runtime(base_path)
seed_dir = base_path / "data" / "seed"

seeded = []
for path in sorted(seed_dir.glob("*.json")):
    payload = DatasetPayload.model_validate_json(path.read_text(encoding="utf-8"))
    snapshot = runtime.import_dataset(payload)
    seeded.append(
        {
            "dataset_id": snapshot.dataset.id,
            "rows": snapshot.dataset.row_count,
            "orbits": len(snapshot.orbit_classes),
            "benchmark_suite": snapshot.benchmark.suite_name if snapshot.benchmark else "n/a",
        }
    )

print("Seed complete:")
for item in seeded:
    print(f"- {item['dataset_id']}: {item['rows']} rows, {item['orbits']} orbit families, suite {item['benchmark_suite']}")
'@ | uv run --no-sync --project apps/api python -
