from __future__ import annotations

from collections import Counter
from math import sqrt
from time import perf_counter

from orbit_contracts import (
    BaselineFamily,
    RetrievalChannelResult,
    RetrievalComparison,
    RetrievalHit,
    RetrievalQuery,
    RowSpec,
    TerminalType,
)


def tokenize(text: str) -> list[str]:
    return [token.strip().lower() for token in text.replace("-", " ").split() if token.strip()]


def row_terms(row_spec: RowSpec) -> list[str]:
    terms = [row_spec.label.lower(), row_spec.terminal_component, row_spec.terminal_type.value]
    terms.extend(tokenize(row_spec.label))
    terms.extend(str(value) for value in row_spec.sequence[:10])
    terms.extend([f"period{len(row_spec.cycle)}", f"phase{row_spec.phase_offset}"])
    if row_spec.terminal_type == TerminalType.SINK:
        terms.append("sink")
    return terms


def cosine_similarity(left_terms: list[str], right_terms: list[str]) -> float:
    left = Counter(left_terms)
    right = Counter(right_terms)
    overlap = set(left) & set(right)
    numerator = sum(left[token] * right[token] for token in overlap)
    left_norm = sqrt(sum(value * value for value in left.values()))
    right_norm = sqrt(sum(value * value for value in right.values()))
    if not left_norm or not right_norm:
        return 0.0
    return numerator / (left_norm * right_norm)


def prefix_overlap(query_terms: list[str], row_spec: RowSpec) -> float:
    if not row_spec.prefix:
        return 0.0
    prefix_terms = {str(value) for value in row_spec.prefix}
    overlap = len(prefix_terms & set(query_terms))
    return overlap / max(1, len(prefix_terms))


def memory_overlap(query_terms: list[str], row_spec: RowSpec) -> float:
    sequence_terms = {str(value) for value in row_spec.sequence}
    overlap = len(sequence_terms & set(query_terms))
    return overlap / max(1, min(len(sequence_terms), len(query_terms) or 1))


def graph_score(query: RetrievalQuery, row_spec: RowSpec) -> tuple[float, str]:
    score = 0.15 * row_spec.confidence
    reasons = [f"orbit confidence {row_spec.confidence}"]
    if query.orbit_id and row_spec.terminal_component == query.orbit_id:
        score += 0.55
        reasons.append("explicit family match")
    if len(row_spec.cycle) == 3 and "3" in tokenize(query.text):
        score += 0.35
        reasons.append("3-cycle family")
    if len(row_spec.cycle) == 8 and "8" in tokenize(query.text):
        score += 0.35
        reasons.append("8-cycle family")
    if row_spec.terminal_type == TerminalType.SINK and "sink" in tokenize(query.text):
        score += 0.4
        reasons.append("sink family")
    return score, ", ".join(reasons)


def hybrid_bonus(query: RetrievalQuery, row_spec: RowSpec) -> tuple[float, str]:
    score = 0.0
    reasons: list[str] = []
    terms = tokenize(query.text)
    if query.orbit_id and row_spec.terminal_component == query.orbit_id:
        score += 0.6
        reasons.append("explicit orbit match")
    if "sink" in terms and row_spec.terminal_type == TerminalType.SINK:
        score += 0.5
        reasons.append("sink class match")
    if any(term in {"3", "3cycle", "period3"} for term in terms) and len(row_spec.cycle) == 3:
        score += 0.45
        reasons.append("period 3 match")
    if any(term in {"8", "8cycle", "period8"} for term in terms) and len(row_spec.cycle) == 8:
        score += 0.45
        reasons.append("period 8 match")
    if query.phase is not None and row_spec.phase_offset == query.phase:
        score += 0.2
        reasons.append("phase-aligned")
    score += 0.15 * row_spec.confidence
    reasons.append(f"confidence {row_spec.confidence}")
    return score, ", ".join(reasons)


def rank_hits(row_specs: list[RowSpec], query: RetrievalQuery, family: BaselineFamily) -> RetrievalChannelResult:
    started = perf_counter()
    query_terms = tokenize(query.text)
    hits: list[RetrievalHit] = []
    for row_spec in row_specs:
        semantic_score = cosine_similarity(query_terms, row_terms(row_spec))
        if family == BaselineFamily.VECTOR:
            total = semantic_score
            reason = "semantic-only"
        elif family == BaselineFamily.GRAPH:
            bonus, reason = graph_score(query, row_spec)
            total = bonus + (semantic_score * 0.25)
        elif family == BaselineFamily.MEMORY:
            overlap = memory_overlap(query_terms, row_spec)
            total = overlap + (prefix_overlap(query_terms, row_spec) * 0.3)
            reason = "exact-state overlap"
        else:
            bonus, reason = hybrid_bonus(query, row_spec)
            total = semantic_score + bonus
        hits.append(
            RetrievalHit(
                row_id=row_spec.row_id,
                label=row_spec.label,
                score=round(total, 3),
                channel=family.value,
                reason=reason,
                orbit_id=row_spec.terminal_component,
                phase=row_spec.phase_offset,
            )
        )
    hits.sort(key=lambda item: item.score, reverse=True)
    elapsed = round((perf_counter() - started) * 1000, 3)
    notes = {
        BaselineFamily.VECTOR: ["Vector sidecar for semantic lookup."],
        BaselineFamily.GRAPH: ["Graph-style family matching without phase reasoning."],
        BaselineFamily.MEMORY: ["File-memory proxy using exact sequence overlap."],
        BaselineFamily.HYBRID: ["Semantic retrieval blended with orbit family and phase."],
    }[family]
    return RetrievalChannelResult(family=family, hits=hits[: query.limit], latency_ms=elapsed, notes=notes)


def compare_retrieval(row_specs: list[RowSpec], query: RetrievalQuery) -> RetrievalComparison:
    channels = [
        rank_hits(row_specs, query, family)
        for family in (
            BaselineFamily.VECTOR,
            BaselineFamily.GRAPH,
            BaselineFamily.MEMORY,
            BaselineFamily.HYBRID,
        )
    ]
    return RetrievalComparison(query=query, channels=channels)
