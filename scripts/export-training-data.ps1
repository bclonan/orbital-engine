$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"
$env:PYTHONPATH = "apps/api/src;packages/contracts/src;packages/orbit-engine/src;packages/ai-core/src"

Set-Location "$PSScriptRoot\.."

@'
from pathlib import Path

from orbit_ai import export_training_bundle
from orbit_contracts import DatasetPayload
from orbit_engine import build_orbit_index

base_path = Path.cwd()
seed_dir = base_path / "data" / "seed"
output_root = base_path / "data" / "artifacts" / "training"

for path in sorted(seed_dir.glob("*.json")):
    dataset = DatasetPayload.model_validate_json(path.read_text(encoding="utf-8"))
    orbit_classes, row_specs = build_orbit_index(dataset.rows)
    target_dir = output_root / dataset.dataset.id
    manifest = export_training_bundle(dataset, orbit_classes, row_specs, target_dir)
    print(f"Exported {dataset.dataset.id} training bundle to {manifest['output_dir']}")
    for name, meta in manifest["files"].items():
        print(f"- {name}: {meta['count']} records")
'@ | uv run --no-sync --project apps/api python -
