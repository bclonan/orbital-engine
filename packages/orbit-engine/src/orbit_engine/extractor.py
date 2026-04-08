from __future__ import annotations

from collections import defaultdict
from typing import Any, Sequence

from orbit_contracts import OrbitClass, RowSpec, SequenceRow, TerminalType


def rotate_to_canonical(cycle: list[int]) -> list[int]:
    rotations = [cycle[index:] + cycle[:index] for index in range(len(cycle))]
    return min(rotations)


def _count_repetitions(sequence: Sequence[Any], start: int, cycle: Sequence[Any]) -> tuple[int, int]:
    if not cycle:
        return 0, 0
    matches = 0
    index = start
    cycle_length = len(cycle)
    while index < len(sequence):
        expected = cycle[(index - start) % cycle_length]
        if sequence[index] != expected:
            break
        matches += 1
        index += 1
    return matches // cycle_length, matches


def extract_orbit(sequence: Sequence[Any], max_cycle_len: int = 16) -> dict[str, Any]:
    sequence = list(sequence)
    sequence_length = len(sequence)
    if sequence_length < 3:
        raise ValueError("sequence must have length >= 3")

    best: dict[str, Any] | None = None
    best_score = (-1, -1, sequence_length)
    for start in range(sequence_length - 2):
        longest_candidate = min(max_cycle_len, max(1, (sequence_length - start) // 2))
        for cycle_length in range(1, longest_candidate + 1):
            cycle = sequence[start : start + cycle_length]
            repetitions, matched = _count_repetitions(sequence, start, cycle)
            if repetitions < 2:
                continue
            score = (repetitions, matched, -start)
            if score <= best_score:
                continue
            best_score = score
            best = {
                "prefix": sequence[:start],
                "cycle": cycle,
                "cycle_length": len(cycle),
                "tail_start": start,
                "repetitions": repetitions,
                "matched": matched,
            }

    if best is None:
        return {
            "prefix": sequence,
            "cycle": [sequence[-1]],
            "cycle_length": 1,
            "tail_start": sequence_length - 1,
            "repetitions": 1,
            "anomaly_score": 1.0,
        }

    matched_end = best["tail_start"] + best["matched"]
    mismatches = max(0, sequence_length - matched_end)
    anomaly_score = mismatches / max(1, sequence_length - best["tail_start"])
    return {
        "prefix": best["prefix"],
        "cycle": best["cycle"],
        "cycle_length": best["cycle_length"],
        "tail_start": best["tail_start"],
        "repetitions": best["repetitions"],
        "anomaly_score": anomaly_score,
    }


def analyze_sequence(sequence: list[int]) -> tuple[list[int], list[int], TerminalType, int]:
    seen: dict[int, int] = {}
    for index, value in enumerate(sequence):
        if value in seen:
            start = seen[value]
            cycle = sequence[start:index]
            cycle = cycle or [value]
            terminal_type = TerminalType.SINK if len(cycle) == 1 else TerminalType.CYCLE
            return sequence[:start], cycle, terminal_type, start
        seen[value] = index
    final_value = sequence[-1]
    terminal_type = TerminalType.SINK if final_value == 0 else TerminalType.CYCLE
    return sequence[:-1], [final_value], terminal_type, len(sequence) - 1


def orbit_id_from_cycle(terminal_type: TerminalType, cycle: list[int]) -> str:
    if terminal_type == TerminalType.SINK:
        return f"orbit-sink-{'-'.join(str(value) for value in cycle)}"
    return f"orbit-c{len(cycle)}-{'-'.join(str(value) for value in cycle)}"


def estimate_confidence(sequence: list[int], start_index: int, cycle: list[int]) -> float:
    cycle_length = max(1, len(cycle))
    suffix_length = len(sequence) - start_index
    repetitions = suffix_length / cycle_length if cycle_length else 1.0
    repetition_score = min(1.0, repetitions / 3.0)
    prefix_penalty = min(0.2, start_index / max(len(sequence), 1))
    sink_bonus = 0.08 if len(cycle) == 1 else 0.0
    confidence = 0.56 + (0.34 * repetition_score) + sink_bonus - prefix_penalty
    return round(max(0.05, min(confidence, 0.99)), 3)


def extract_row_spec(row: SequenceRow) -> RowSpec:
    prefix, cycle, terminal_type, start_index = analyze_sequence(row.sequence)
    canonical_cycle = rotate_to_canonical(cycle)
    row_cycle_index = (len(row.sequence) - start_index - 1) % len(cycle)
    current_value = cycle[row_cycle_index]
    phase_offset = canonical_cycle.index(current_value)
    orbit_id = orbit_id_from_cycle(terminal_type, canonical_cycle)
    confidence = estimate_confidence(row.sequence, start_index, cycle)
    return RowSpec(
        row_id=row.id,
        label=row.label,
        sequence=row.sequence,
        prefix=prefix,
        terminal_component=orbit_id,
        terminal_type=terminal_type,
        cycle=canonical_cycle,
        phase_offset=phase_offset,
        convergence_length=len(prefix),
        confidence=confidence,
    )


def build_orbit_index(rows: list[SequenceRow]) -> tuple[list[OrbitClass], list[RowSpec]]:
    row_specs = [extract_row_spec(row) for row in rows]
    grouped: dict[str, list[RowSpec]] = defaultdict(list)
    for row_spec in row_specs:
        grouped[row_spec.terminal_component].append(row_spec)

    orbit_classes: list[OrbitClass] = []
    for orbit_id, members in sorted(grouped.items()):
        sample = members[0]
        label = f"{sample.terminal_type.value.upper()} / period {len(sample.cycle)}"
        signature = "|".join(str(value) for value in sample.cycle)
        feeder_count = len({tuple(member.prefix) for member in members if member.prefix})
        orbit_classes.append(
            OrbitClass(
                id=orbit_id,
                signature=signature,
                label=label,
                terminal_type=sample.terminal_type,
                nodes=sample.cycle,
                member_row_ids=[member.row_id for member in members],
                period=len(sample.cycle),
                feeder_count=feeder_count,
                confidence=round(sum(member.confidence for member in members) / len(members), 3),
            )
        )
    return orbit_classes, row_specs
