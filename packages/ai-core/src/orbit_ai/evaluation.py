from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Any

import yaml

from orbit_contracts import DatasetPayload
from orbit_engine import build_orbit_index, build_reconstruction_contract

from .benchmarks import run_benchmark


@dataclass
class EvalExampleSet:
    next_state_prediction: list[dict[str, Any]]
    retrieval_rerank: list[dict[str, Any]]
    anomaly_classification: list[dict[str, Any]]


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_export_bundle(manifest_path: Path) -> tuple[dict[str, Any], EvalExampleSet]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = manifest["files"]
    bundle = EvalExampleSet(
        next_state_prediction=_load_jsonl(Path(files["next_state_prediction"]["path"])),
        retrieval_rerank=_load_jsonl(Path(files["retrieval_rerank"]["path"])),
        anomaly_classification=_load_jsonl(Path(files["anomaly_classification"]["path"])),
    )
    return manifest, bundle


def _macro_f1(actual: list[str], predicted: list[str]) -> float:
    labels = sorted(set(actual) | set(predicted))
    scores: list[float] = []
    for label in labels:
        tp = sum(1 for a, p in zip(actual, predicted) if a == label and p == label)
        fp = sum(1 for a, p in zip(actual, predicted) if a != label and p == label)
        fn = sum(1 for a, p in zip(actual, predicted) if a == label and p != label)
        if tp == 0 and fp == 0 and fn == 0:
            scores.append(1.0)
            continue
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        if precision + recall == 0:
            scores.append(0.0)
        else:
            scores.append(2 * precision * recall / (precision + recall))
    return round(mean(scores) if scores else 0.0, 3)


def _predict_next_state(example: dict[str, Any], mode: str) -> int:
    row = example["input"]["row_features"]
    sequence = row["sequence"]
    planner_candidates = example["input"].get("planner_candidates", [])
    if mode == "raw":
        return sequence[-1]
    if mode == "sidecar":
        return planner_candidates[0]["next_state"]
    if mode == "adapter":
        return planner_candidates[0]["next_state"] if row["confidence"] >= 0.6 else planner_candidates[-1]["next_state"]
    return planner_candidates[0]["next_state"]


def _predict_retrieval_hits(example: dict[str, Any], mode: str) -> list[str]:
    channels = {channel["family"]: channel for channel in example["input"]["channels"]}
    selected = {
        "raw": channels["vector"],
        "sidecar": channels["hybrid"],
        "adapter": channels["hybrid"] if channels["hybrid"]["latency_ms"] <= channels["graph"]["latency_ms"] * 1.5 else channels["graph"],
        "sft": channels["hybrid"],
    }[mode]
    return [hit["row_id"] for hit in selected["hits"][:3]]


def _predict_anomaly_label(example: dict[str, Any], mode: str) -> str:
    row = example["input"]
    score = row["anomaly_score"]
    reason = row["anomaly_reason"]
    terminal_type = row["terminal_type"]
    if mode == "raw":
        if terminal_type == "sink" and score >= 0.5:
            return "unexpected_sink"
        if score >= 0.7:
            return "delayed_convergence"
        return "within_orbit"
    if row.get("scored_type"):
        return row["scored_type"]
    if "delayed convergence" in reason:
        return "delayed_convergence"
    if terminal_type == "sink" and score >= 0.5:
        return "unexpected_sink"
    return "within_orbit"


def _precision_at_k(actual: list[str], expected: list[str]) -> float:
    if not actual:
        return 0.0
    return sum(1 for row_id in actual if row_id in expected) / len(actual)


def evaluate_mode(mode: str, bundle: EvalExampleSet, benchmark_metrics: dict[str, float]) -> dict[str, Any]:
    planner_scores = []
    sink_calibration = []
    for example in bundle.next_state_prediction:
        predicted = _predict_next_state(example, mode)
        target = example["target"]["expected_next_state"]
        planner_scores.append(int(predicted == target))
        if example["target"].get("expected_sink_risk_max") is not None:
            top_score = example["input"]["planner_candidates"][0]["score"] if example["input"]["planner_candidates"] else 0.0
            estimated_sink_risk = round(1 - top_score, 3)
            sink_calibration.append(int(estimated_sink_risk <= example["target"]["expected_sink_risk_max"]))
    planner_accuracy = round(sum(planner_scores) / len(planner_scores), 3) if planner_scores else 0.0
    sink_risk_calibration = round(sum(sink_calibration) / len(sink_calibration), 3) if sink_calibration else 1.0

    retrieval_precisions = []
    retrieval_latencies = []
    for example in bundle.retrieval_rerank:
        predicted = _predict_retrieval_hits(example, mode)
        retrieval_precisions.append(_precision_at_k(predicted, example["target"]["relevant_row_ids"]))
        family = {
            "raw": "vector",
            "sidecar": "hybrid",
            "adapter": "hybrid",
            "sft": "hybrid",
        }[mode]
        latency = next(channel["latency_ms"] for channel in example["input"]["channels"] if channel["family"] == family)
        retrieval_latencies.append(latency)
    retrieval_precision = round(mean(retrieval_precisions), 3) if retrieval_precisions else 0.0
    avg_latency_ms = round(mean(retrieval_latencies), 3) if retrieval_latencies else 0.0

    actual_labels = [example["target"]["label"] for example in bundle.anomaly_classification]
    predicted_labels = [_predict_anomaly_label(example, mode) for example in bundle.anomaly_classification]
    anomaly_f1 = _macro_f1(actual_labels, predicted_labels)

    task_success = round(mean([planner_accuracy, retrieval_precision, anomaly_f1]), 3)

    return {
        "mode": mode,
        "replay_exactness": benchmark_metrics["replay_exactness"],
        "answer_fidelity": task_success,
        "compression_ratio": benchmark_metrics["compression_ratio"],
        "token_reduction_fraction": benchmark_metrics["token_reduction"],
        "token_reduction_x": benchmark_metrics["compression_ratio"],
        "planner_state_accuracy": planner_accuracy,
        "sink_risk_calibration": sink_risk_calibration,
        "retrieval_precision": retrieval_precision,
        "anomaly_f1": anomaly_f1,
        "avg_latency_ms": avg_latency_ms,
        "latency_budget_ratio": benchmark_metrics["latency_budget_ratio"],
        "task_success": task_success,
        "full_weight_update_required": mode in {"adapter", "sft"},
        "explicit_memory_adaptation_visible": mode in {"sidecar", "adapter", "sft"},
    }


def evaluate_validation_gates(results: dict[str, dict[str, Any]], gates: dict[str, Any]) -> list[dict[str, Any]]:
    raw = results["raw"]
    sidecar = results["sidecar"]
    adapter = results["adapter"]
    sft = results["sft"]

    def relative_gain(value: float, baseline: float) -> float:
        if baseline <= 0:
            return 1.0 if value > 0 else 0.0
        return (value - baseline) / baseline

    frontier_advantage = (
        sidecar["task_success"] >= raw["task_success"]
        and sidecar["retrieval_precision"] >= raw["retrieval_precision"]
        and sidecar["avg_latency_ms"] <= raw["avg_latency_ms"] * 1.5
    )

    summaries = []
    for hypothesis in gates["hypotheses"]:
        hid = hypothesis["id"]
        status = "watch"
        observed: dict[str, Any]
        if hid == "H1":
            observed = {
                "replay_exactness": sidecar["replay_exactness"],
                "answer_fidelity": sidecar["answer_fidelity"],
            }
            if (
                observed["replay_exactness"] >= hypothesis["success_gate"]["replay_exactness_min"]
                and observed["answer_fidelity"] >= hypothesis["success_gate"]["answer_fidelity_min"]
            ):
                status = "pass"
            elif (
                observed["replay_exactness"] < hypothesis["kill_gate"]["replay_exactness_max"]
                or observed["answer_fidelity"] < hypothesis["kill_gate"]["answer_fidelity_max"]
            ):
                status = "kill"
        elif hid == "H2":
            success_regression = sidecar["task_success"] - raw["task_success"]
            observed = {
                "token_reduction_x": sidecar["token_reduction_x"],
                "success_regression": round(success_regression, 3),
            }
            if (
                observed["token_reduction_x"] >= hypothesis["success_gate"]["token_reduction_median_x"]
                and observed["success_regression"] >= hypothesis["success_gate"]["success_regression_max"]
            ):
                status = "pass"
            elif (
                observed["token_reduction_x"] < hypothesis["kill_gate"]["token_reduction_median_x"]
                or observed["success_regression"] <= hypothesis["kill_gate"]["success_regression_min"]
            ):
                status = "kill"
        elif hid == "H3":
            f1_gain_points = round((sidecar["anomaly_f1"] - raw["anomaly_f1"]) * 100, 3)
            observed = {"f1_gain_points": f1_gain_points}
            if f1_gain_points >= hypothesis["success_gate"]["f1_gain_points_min"]:
                status = "pass"
            elif f1_gain_points <= hypothesis["kill_gate"]["f1_gain_points_max"]:
                status = "kill"
        elif hid == "H4":
            gain = round(relative_gain(sidecar["planner_state_accuracy"], raw["planner_state_accuracy"]), 3)
            observed = {"relative_gain": gain}
            if gain >= hypothesis["success_gate"]["relative_gain_min"]:
                status = "pass"
            elif gain <= hypothesis["kill_gate"]["relative_gain_max"]:
                status = "kill"
        elif hid == "H5":
            observed = {"frontier_advantage": frontier_advantage}
            status = "pass" if frontier_advantage else "kill"
        else:
            observed = {
                "full_weight_update_required": sidecar["full_weight_update_required"],
                "explicit_memory_adaptation_visible": sidecar["explicit_memory_adaptation_visible"],
                "adapter_requires_weights": adapter["full_weight_update_required"],
                "sft_requires_weights": sft["full_weight_update_required"],
            }
            if (
                observed["full_weight_update_required"] == hypothesis["success_gate"]["full_weight_update_required"]
                and observed["explicit_memory_adaptation_visible"] == hypothesis["success_gate"]["explicit_memory_adaptation_visible"]
            ):
                status = "pass"
            elif observed["adapter_requires_weights"] or observed["sft_requires_weights"]:
                status = "watch"
        summaries.append(
            {
                "id": hid,
                "name": hypothesis["name"],
                "status": status,
                "observed": observed,
            }
        )
    return summaries


def run_eval_report(
    manifest_path: Path,
    dataset_path: Path,
    validation_gates_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    manifest, bundle = load_export_bundle(manifest_path)
    dataset = DatasetPayload.model_validate_json(dataset_path.read_text(encoding="utf-8"))
    orbit_classes, row_specs = build_orbit_index(dataset.rows)
    reconstruction = build_reconstruction_contract(dataset.rows, dataset.dataset.field)
    benchmark = run_benchmark(dataset, orbit_classes, row_specs, reconstruction, f"eval-{dataset.dataset.id}")
    benchmark_metrics = {metric.name: metric.value for metric in benchmark.metrics}

    results = {
        mode: evaluate_mode(mode, bundle, benchmark_metrics)
        for mode in ("raw", "sidecar", "adapter", "sft")
    }

    gates = yaml.safe_load(validation_gates_path.read_text(encoding="utf-8"))
    hypothesis_results = evaluate_validation_gates(results, gates)

    report = {
        "dataset_id": manifest["dataset_id"],
        "dataset_version": manifest["dataset_version"],
        "manifest_path": str(manifest_path),
        "benchmark_suite": benchmark.suite_name,
        "modes": results,
        "hypotheses": hypothesis_results,
        "summary": {
            "passes": sum(1 for item in hypothesis_results if item["status"] == "pass"),
            "kills": sum(1 for item in hypothesis_results if item["status"] == "kill"),
        },
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{manifest['dataset_id']}-eval-report.json"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    markdown_lines = [
        f"# Eval Report: {manifest['dataset_id']}",
        "",
        f"- Benchmark suite: `{benchmark.suite_name}`",
        f"- Dataset version: `{manifest['dataset_version']}`",
        "",
        "## Modes",
        "",
    ]
    for mode, metrics in results.items():
        markdown_lines.append(f"### {mode}")
        markdown_lines.append("")
        for key, value in metrics.items():
            markdown_lines.append(f"- `{key}`: {value}")
        markdown_lines.append("")
    markdown_lines.append("## Hypotheses")
    markdown_lines.append("")
    for hypothesis in hypothesis_results:
        markdown_lines.append(f"- `{hypothesis['id']}` {hypothesis['name']}: **{hypothesis['status']}**")
    markdown_path = output_dir / f"{manifest['dataset_id']}-eval-report.md"
    markdown_path.write_text("\n".join(markdown_lines), encoding="utf-8")
    return report
