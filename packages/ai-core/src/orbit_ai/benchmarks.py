from __future__ import annotations

from statistics import mean

from orbit_contracts import (
    BaselineFamily,
    BaselineScorecard,
    BenchmarkMetric,
    BenchmarkReport,
    DatasetPayload,
    OrbitClass,
    PlannerScoreRequest,
    ReconstructionContract,
    RetrievalQuery,
    RowSpec,
)
from orbit_engine.modmath import vector_matrix_multiply

from .anomalies import score_sequence
from .planner import score_plan
from .retrieval import compare_retrieval


def precision_at_k(actual: list[str], expected: list[str]) -> float:
    if not actual:
        return 0.0
    matches = sum(1 for row_id in actual if row_id in expected)
    return matches / len(actual)


def status_for_threshold(value: float, target: float, higher_is_better: bool = True) -> str:
    if higher_is_better:
        return "pass" if value >= target else "watch"
    return "pass" if value <= target else "watch"


def run_benchmark(
    dataset: DatasetPayload,
    orbit_classes: list[OrbitClass],
    row_specs: list[RowSpec],
    reconstruction: ReconstructionContract,
    run_id: str,
) -> BenchmarkReport:
    raw_cells = dataset.dataset.row_count * dataset.dataset.column_count
    compact_units = sum(len(orbit.nodes) for orbit in orbit_classes) + len(row_specs) * 3
    compression_ratio = raw_cells / compact_units if compact_units else 0.0
    token_reduction = 1.0 - (compact_units / raw_cells) if raw_cells else 0.0

    reconstruction_hits = 0
    for row in dataset.rows:
        rebuilt = vector_matrix_multiply(
            reconstruction.coefficients[row.id],
            reconstruction.basis_rows,
            reconstruction.prime,
        )
        reconstruction_hits += int(rebuilt == [value % reconstruction.prime for value in row.sequence])
    replay_exactness = reconstruction_hits / len(dataset.rows) if dataset.rows else 1.0

    family_precisions: dict[BaselineFamily, list[float]] = {family: [] for family in BaselineFamily}
    family_latencies: dict[BaselineFamily, list[float]] = {family: [] for family in BaselineFamily}
    hybrid_wins = 0
    retrieval_tasks = dataset.retrieval_tasks or []
    for task in retrieval_tasks:
        comparison = compare_retrieval(row_specs, RetrievalQuery(text=task.text, limit=3))
        precision_by_family: dict[BaselineFamily, float] = {}
        for channel in comparison.channels:
            precision = precision_at_k([hit.row_id for hit in channel.hits], task.expected_row_ids)
            family_precisions[channel.family].append(precision)
            family_latencies[channel.family].append(channel.latency_ms)
            precision_by_family[channel.family] = precision
        hybrid_wins += int(
            precision_by_family.get(BaselineFamily.HYBRID, 0.0) > precision_by_family.get(BaselineFamily.VECTOR, 0.0)
        )
    hybrid_win_rate = hybrid_wins / len(retrieval_tasks) if retrieval_tasks else 1.0

    anomaly_hits = 0
    anomaly_total = len(dataset.anomaly_rows)
    for anomaly in dataset.anomaly_rows:
        _, anomaly_type = score_sequence(anomaly.id, anomaly.label, anomaly.sequence, orbit_classes, row_specs)
        anomaly_hits += int(anomaly_type == anomaly.expected_type)
    anomaly_f1 = anomaly_hits / anomaly_total if anomaly_total else 1.0

    row_spec_map = {row.row_id: row for row in row_specs}
    planner_hits = 0
    planner_total = len(dataset.planner_tasks)
    for task in dataset.planner_tasks:
        row_spec = row_spec_map[task.row_id]
        response = score_plan(row_spec, PlannerScoreRequest(row_id=task.row_id))
        planner_hits += int(response.candidates[0].next_state == task.expected_next_state)
        if task.expected_sink_risk_max is not None:
            planner_hits += int(response.sink_risk <= task.expected_sink_risk_max)
            planner_total += 1
    planner_accuracy = planner_hits / planner_total if planner_total else 1.0

    vector_latency = mean(family_latencies[BaselineFamily.VECTOR]) if family_latencies[BaselineFamily.VECTOR] else 1.0
    hybrid_latency = mean(family_latencies[BaselineFamily.HYBRID]) if family_latencies[BaselineFamily.HYBRID] else 1.0
    latency_ratio = hybrid_latency / vector_latency if vector_latency else 1.0

    scorecards = [
        BaselineScorecard(
            family=family,
            retrieval_precision=round(mean(scores), 3) if scores else 0.0,
            avg_latency_ms=round(mean(family_latencies[family]), 3) if family_latencies[family] else 0.0,
            notes=[
                "Current implementation is a local proxy baseline for benchmark scaffolding.",
                "Replace with external baseline services as evaluation depth grows.",
            ],
        )
        for family, scores in family_precisions.items()
    ]

    metrics = [
        BenchmarkMetric(
            name="replay_exactness",
            value=round(replay_exactness, 3),
            target=0.999,
            status=status_for_threshold(replay_exactness, 0.999),
            detail="Exact modular replay of seeded traces.",
        ),
        BenchmarkMetric(
            name="compression_ratio",
            value=round(compression_ratio, 2),
            target=10.0,
            status=status_for_threshold(compression_ratio, 10.0),
            detail="Raw cell count divided by canonical orbit representation units.",
        ),
        BenchmarkMetric(
            name="token_reduction",
            value=round(token_reduction, 3),
            target=0.30,
            status=status_for_threshold(token_reduction, 0.30),
            detail="Estimated prompt-footprint reduction from compact row specs.",
        ),
        BenchmarkMetric(
            name="hybrid_retrieval_win_rate",
            value=round(hybrid_win_rate, 3),
            target=0.55,
            status=status_for_threshold(hybrid_win_rate, 0.55),
            detail="Pairwise win rate of hybrid retrieval over vector-only retrieval.",
        ),
        BenchmarkMetric(
            name="anomaly_detection_f1",
            value=round(anomaly_f1, 3),
            target=0.80,
            status=status_for_threshold(anomaly_f1, 0.80),
            detail="Controlled off-orbit and sink-risk anomaly detection quality.",
        ),
        BenchmarkMetric(
            name="planner_state_accuracy",
            value=round(planner_accuracy, 3),
            target=0.65,
            status=status_for_threshold(planner_accuracy, 0.65),
            detail="Top-1 next-state correctness for stateful planning traces.",
        ),
        BenchmarkMetric(
            name="latency_budget_ratio",
            value=round(latency_ratio, 3),
            target=1.5,
            status=status_for_threshold(latency_ratio, 1.5, higher_is_better=False),
            detail="Hybrid interactive query p95 proxy relative to vector-only path.",
        ),
    ]
    notes = [
        "OrbitBench is the primary suite; benchmark scaffolding also exposes vector, graph, and memory proxy baselines.",
        "The current seed remains synthetic. Replace or augment it with real agent or workflow traces before making broader claims.",
    ]
    return BenchmarkReport(
        dataset_id=dataset.dataset.id,
        run_id=run_id,
        suite_name="OrbitBench",
        metrics=metrics,
        scorecards=scorecards,
        notes=notes,
    )
