from __future__ import annotations

from statistics import median

from orbit_contracts import OrbitClass, RowSpec, SequenceRow, TerminalType
from orbit_engine.extractor import extract_row_spec


def score_row_spec(row_spec: RowSpec, orbit_classes: list[OrbitClass], row_specs: list[RowSpec]) -> tuple[float, str]:
    orbit_map = {orbit.id: orbit for orbit in orbit_classes}
    family = orbit_map[row_spec.terminal_component]
    family_rows = [item for item in row_specs if item.terminal_component == row_spec.terminal_component]
    baseline = median([item.convergence_length for item in family_rows]) if family_rows else 0
    score = 0.08
    reason = "within orbit band"
    if row_spec.terminal_type == TerminalType.SINK and family.period == 1 and row_spec.convergence_length > 0:
        score = 0.55
        reason = "sink reached through a feeder path"
    if row_spec.convergence_length > baseline + 1:
        score = max(score, 0.72)
        reason = "delayed convergence relative to family baseline"
    return round(score, 3), reason


def score_sequence(
    row_id: str,
    label: str,
    sequence: list[int],
    orbit_classes: list[OrbitClass],
    row_specs: list[RowSpec],
) -> tuple[RowSpec, str]:
    candidate = extract_row_spec(SequenceRow(id=row_id, label=label, sequence=sequence))
    score, reason = score_row_spec(candidate, orbit_classes, row_specs)
    candidate.anomaly_score = score
    candidate.anomaly_reason = reason
    anomaly_type = "off_orbit"
    if candidate.terminal_type == TerminalType.SINK:
        anomaly_type = "unexpected_sink"
    elif "delayed convergence" in reason:
        anomaly_type = "delayed_convergence"
    return candidate, anomaly_type

