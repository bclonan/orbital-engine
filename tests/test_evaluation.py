from pathlib import Path

from orbit_ai.evaluation import run_eval_report
from orbit_ai.training_export import export_training_bundle
from orbit_contracts import DatasetPayload
from orbit_engine import build_orbit_index


def load_dataset(dataset_id: str = "reference-orbit-sequences") -> DatasetPayload:
    path = Path(__file__).resolve().parents[1] / "data" / "seed" / f"{dataset_id}.json"
    return DatasetPayload.model_validate_json(path.read_text(encoding="utf-8"))


def test_eval_report_runs_against_validation_gates(tmp_path):
    dataset = load_dataset()
    orbit_classes, row_specs = build_orbit_index(dataset.rows)
    bundle_dir = tmp_path / dataset.dataset.id
    export_training_bundle(dataset, orbit_classes, row_specs, bundle_dir)

    report = run_eval_report(
        bundle_dir / "manifest.json",
        Path(__file__).resolve().parents[1] / "data" / "seed" / f"{dataset.dataset.id}.json",
        Path(__file__).resolve().parents[1] / "benchmarks" / "validation-gates.yaml",
        tmp_path / "reports",
    )

    assert report["dataset_id"] == dataset.dataset.id
    assert set(report["modes"]) == {"raw", "sidecar", "adapter", "sft"}
    assert len(report["hypotheses"]) == 6
