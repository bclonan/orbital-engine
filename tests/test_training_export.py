import json
from pathlib import Path

from orbit_ai.training_export import export_training_bundle
from orbit_contracts import DatasetPayload
from orbit_engine import build_orbit_index


def load_dataset() -> DatasetPayload:
    path = Path(__file__).resolve().parents[1] / "data" / "seed" / "reference-orbit-sequences.json"
    return DatasetPayload.model_validate_json(path.read_text(encoding="utf-8"))


def test_training_bundle_export_creates_expected_files(tmp_path):
    dataset = load_dataset()
    orbit_classes, row_specs = build_orbit_index(dataset.rows)

    manifest = export_training_bundle(dataset, orbit_classes, row_specs, tmp_path)

    manifest_path = tmp_path / "manifest.json"
    assert manifest_path.exists()
    assert manifest["files"]["next_state_prediction"]["count"] == len(dataset.planner_tasks)
    assert manifest["files"]["retrieval_rerank"]["count"] == len(dataset.retrieval_tasks)
    assert manifest["files"]["anomaly_classification"]["count"] == len(dataset.rows) + len(dataset.anomaly_rows)

    next_state_path = tmp_path / "next_state_prediction.jsonl"
    first_record = json.loads(next_state_path.read_text(encoding="utf-8").splitlines()[0])
    assert first_record["task_type"] == "next_state_prediction"
