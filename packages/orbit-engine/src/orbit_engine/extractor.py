from __future__ import annotations

from collections import defaultdict

from orbit_contracts import OrbitClass, RowSpec, SequenceRow, TerminalType


def rotate_to_canonical(cycle: list[int]) -> list[int]:
    rotations = [cycle[index:] + cycle[:index] for index in range(len(cycle))]
    return min(rotations)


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
