from __future__ import annotations

from orbit_contracts import PlannerCandidate, PlannerScoreRequest, PlannerScoreResponse, RowSpec, TerminalType


def score_plan(row_spec: RowSpec, request: PlannerScoreRequest) -> PlannerScoreResponse:
    cycle = row_spec.cycle or [row_spec.sequence[-1]]
    current_state = row_spec.sequence[-1]
    if row_spec.terminal_type == TerminalType.SINK:
        candidates = [PlannerCandidate(next_state=current_state, score=0.99, reason="terminal sink remains fixed")]
        sink_risk = 0.98
        reasoning = ["Current row is already in a sink terminal component.", "Replay is stable but branch flexibility is near zero."]
    else:
        current_index = cycle.index(current_state) if current_state in cycle else row_spec.phase_offset
        predicted: list[PlannerCandidate] = []
        for step in range(min(request.steps, len(cycle))):
            next_state = cycle[(current_index + step + 1) % len(cycle)]
            score = round(max(0.2, 0.92 - (step * 0.18) - (1.0 - row_spec.confidence) * 0.2), 3)
            predicted.append(
                PlannerCandidate(
                    next_state=next_state,
                    score=score,
                    reason="phase-advanced along canonical orbit" if step == 0 else "later orbit continuation",
                )
            )
        candidates = predicted
        sink_risk = round(min(0.85, row_spec.anomaly_score + (0.15 if len(cycle) == 3 else 0.05)), 3)
        reasoning = [
            f"Planner advanced from phase {row_spec.phase_offset} within {row_spec.terminal_component}.",
            "Cycle continuation is preferred over free-form branching for recurrent traces.",
        ]

    return PlannerScoreResponse(
        row_id=row_spec.row_id,
        orbit_id=row_spec.terminal_component,
        sink_risk=sink_risk,
        anomaly_score=row_spec.anomaly_score,
        candidates=candidates,
        reasoning=reasoning,
    )
