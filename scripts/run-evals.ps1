$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"
$env:PYTHONPATH = "apps/api/src;packages/contracts/src;packages/orbit-engine/src;packages/ai-core/src"

Set-Location "$PSScriptRoot\.."

@'
from pathlib import Path

from orbit_ai import run_eval_report

base_path = Path.cwd()
training_root = base_path / "data" / "artifacts" / "training"
seed_root = base_path / "data" / "seed"
gates_path = base_path / "benchmarks" / "validation-gates.yaml"
output_root = base_path / "data" / "artifacts" / "experiments"

for manifest_path in sorted(training_root.glob("*/manifest.json")):
    dataset_id = manifest_path.parent.name
    dataset_path = seed_root / f"{dataset_id}.json"
    output_dir = output_root / dataset_id
    report = run_eval_report(manifest_path, dataset_path, gates_path, output_dir)
    print(f"Evaluated {dataset_id}: {report['summary']['passes']} pass / {report['summary']['kills']} kill")
'@ | uv run --no-sync --project apps/api python -
