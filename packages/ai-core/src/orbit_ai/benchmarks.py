from __future__ import annotations

from statistics import mean

from orbit_contracts import BenchmarkMetric, BenchmarkReport, DatasetPayload, OrbitClass, ReconstructionContract, RetrievalQuery, RowSpec
from orbit_engine.modmath import vector_matrix_multiply

from .anomalies import score_sequence
from .retrieval import compare_retrieval


def precision_at_k(actual: list[str], expected: list[str]) -> float:
    if not actual:
        return 0.0
    matches = sum(1 for row_id in actual if row_id in expected)
    return matches / len(actual)


def run_benchmark(
    dataset: DatasetPayload,
    orbit_classes: list[OrbitClass],
    row_specs: list[RowSpec],
    reconstruction: ReconstructionContract,
    run_id: str,
) -> BenchmarkReport:
    raw_cells = dataset.dataset.row_count * dataset.dataset.column_count
    compressed_units = sum(len(orbit.nodes) for orbit in orbit_classes) + len(row_specs) * 3
    compression_ratio = raw_cells / compressed_units if compressed_units else 0.0
    reconstruction_hits = 0
    for row in dataset.rows:
        rebuilt = vector_matrix_multiply(
            reconstruction.coefficients[row.id],
            reconstruction.basis_rows,
            reconstruction.prime,
        )
        reconstruction_hits += int(rebuilt == [value % reconstruction.prime for value in row.sequence])
    reconstruction_accuracy = reconstruction_hits / len(dataset.rows) if dataset.rows else 1.0

    task_lifts: list[float] = []
    for task in dataset.retrieval_tasks:
        query = RetrievalQuery(text=task.text, limit=3)
        comparison = compare_retrieval(row_specs, query)
        vector_precision = precision_at_k([hit.row_id for hit in comparison.vector_hits], task.expected_row_ids)
        hybrid_precision = precision_at_k([hit.row_id for hit in comparison.hybrid_hits], task.expected_row_ids)
        if vector_precision == 0:
            task_lifts.append(1.0 if hybrid_precision > 0 else 0.0)
        else:
            task_lifts.append((hybrid_precision - vector_precision) / vector_precision)

    anomaly_hits = 0
    for anomaly in dataset.anomaly_rows:
        _, anomaly_type = score_sequence(anomaly.id, anomaly.label, anomaly.sequence, orbit_classes, row_specs)
        anomaly_hits += int(anomaly_type == anomaly.expected_type)

    metrics = [
        BenchmarkMetric(
            name="compression_ratio",
            value=round(compression_ratio, 2),
            target=5.0,
            status="pass" if compression_ratio >= 5 else "watch",
        ),
        BenchmarkMetric(
            name="reconstruction_accuracy",
            value=round(reconstruction_accuracy, 2),
            target=1.0,
            status="pass" if reconstruction_accuracy == 1.0 else "watch",
        ),
        BenchmarkMetric(
            name="hybrid_precision_lift",
            value=round(mean(task_lifts) if task_lifts else 0.0, 2),
            target=0.1,
            status="pass" if (mean(task_lifts) if task_lifts else 0.0) >= 0.1 else "watch",
        ),
        BenchmarkMetric(
            name="anomaly_detection_rate",
            value=round(anomaly_hits / len(dataset.anomaly_rows), 2) if dataset.anomaly_rows else 1.0,
            target=0.8,
            status="pass" if (anomaly_hits / len(dataset.anomaly_rows) if dataset.anomaly_rows else 1.0) >= 0.8 else "watch",
        ),
    ]
    notes = [
        "Hybrid retrieval rewards orbit family and phase matches on top of semantic overlap.",
        "Reconstruction uses exact modular row factorization over F19 and verifies by checksum.",
    ]
    return BenchmarkReport(dataset_id=dataset.dataset.id, run_id=run_id, metrics=metrics, notes=notes)
