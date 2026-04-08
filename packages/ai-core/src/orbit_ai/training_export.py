from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from orbit_contracts import DatasetPayload, OrbitClass, PlannerScoreRequest, RetrievalQuery, RowSpec

from .anomalies import score_sequence
from .planner import score_plan
from .retrieval import compare_retrieval


def _row_features(row_spec: RowSpec) -> dict[str, Any]:
    return {
        "row_id": row_spec.row_id,
        "label": row_spec.label,
        "sequence": row_spec.sequence,
        "prefix": row_spec.prefix,
        "terminal_component": row_spec.terminal_component,
        "terminal_type": row_spec.terminal_type.value,
        "cycle": row_spec.cycle,
        "phase_offset": row_spec.phase_offset,
        "convergence_length": row_spec.convergence_length,
        "anomaly_score": row_spec.anomaly_score,
        "anomaly_reason": row_spec.anomaly_reason,
        "confidence": row_spec.confidence,
    }


def build_next_state_prediction_examples(dataset: DatasetPayload, row_specs: list[RowSpec]) -> list[dict[str, Any]]:
    row_map = {row.row_id: row for row in row_specs}
    examples: list[dict[str, Any]] = []
    for task in dataset.planner_tasks:
        row_spec = row_map[task.row_id]
        planner = score_plan(row_spec, PlannerScoreRequest(row_id=task.row_id))
        examples.append(
            {
                "id": task.id,
                "task_type": "next_state_prediction",
                "input": {
                    "query": "Predict the next likely state for this recurring trace.",
                    "row_features": _row_features(row_spec),
                    "planner_candidates": [candidate.model_dump() for candidate in planner.candidates],
                    "reasoning": planner.reasoning,
                },
                "target": {
                    "expected_next_state": task.expected_next_state,
                    "expected_sink_risk_max": task.expected_sink_risk_max,
                },
            }
        )
    return examples


def build_retrieval_rerank_examples(dataset: DatasetPayload, row_specs: list[RowSpec]) -> list[dict[str, Any]]:
    examples: list[dict[str, Any]] = []
    for task in dataset.retrieval_tasks:
        comparison = compare_retrieval(row_specs, RetrievalQuery(text=task.text, limit=5))
        examples.append(
            {
                "id": task.id,
                "task_type": "retrieval_rerank",
                "input": {
                    "query": task.text,
                    "expected_row_ids": task.expected_row_ids,
                    "channels": [channel.model_dump() for channel in comparison.channels],
                },
                "target": {
                    "relevant_row_ids": task.expected_row_ids,
                    "preferred_family": "hybrid",
                },
            }
        )
    return examples


def build_anomaly_classification_examples(
    dataset: DatasetPayload,
    orbit_classes: list[OrbitClass],
    row_specs: list[RowSpec],
) -> list[dict[str, Any]]:
    examples: list[dict[str, Any]] = []
    for row_spec in row_specs:
        examples.append(
            {
                "id": f"normal-{row_spec.row_id}",
                "task_type": "anomaly_classification",
                "input": {
                    **_row_features(row_spec),
                    "scored_type": "within_orbit",
                },
                "target": {
                    "label": "within_orbit",
                },
            }
        )
    for anomaly in dataset.anomaly_rows:
        scored_spec, predicted_type = score_sequence(
            anomaly.id,
            anomaly.label,
            anomaly.sequence,
            orbit_classes,
            row_specs,
        )
        examples.append(
            {
                "id": anomaly.id,
                "task_type": "anomaly_classification",
                "input": {
                    **_row_features(scored_spec),
                    "scored_type": predicted_type,
                },
                "target": {
                    "label": anomaly.expected_type,
                    "predicted_type": predicted_type,
                },
            }
        )
    return examples


def export_training_bundle(
    dataset: DatasetPayload,
    orbit_classes: list[OrbitClass],
    row_specs: list[RowSpec],
    output_dir: Path,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)

    bundles = {
        "next_state_prediction": build_next_state_prediction_examples(dataset, row_specs),
        "retrieval_rerank": build_retrieval_rerank_examples(dataset, row_specs),
        "anomaly_classification": build_anomaly_classification_examples(dataset, orbit_classes, row_specs),
    }

    manifest = {
        "dataset_id": dataset.dataset.id,
        "dataset_version": dataset.dataset.version,
        "output_dir": str(output_dir),
        "files": {},
    }

    for name, records in bundles.items():
        path = output_dir / f"{name}.jsonl"
        with path.open("w", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record) + "\n")
        manifest["files"][name] = {
            "path": str(path),
            "count": len(records),
        }

    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
