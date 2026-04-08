from __future__ import annotations

from collections import Counter
from math import sqrt

from orbit_contracts import RetrievalComparison, RetrievalHit, RetrievalQuery, RowSpec, TerminalType


def tokenize(text: str) -> list[str]:
    return [token.strip().lower() for token in text.replace("-", " ").split() if token.strip()]


def row_terms(row_spec: RowSpec) -> list[str]:
    terms = [row_spec.label.lower(), row_spec.terminal_component, row_spec.terminal_type.value]
    terms.extend(str(value) for value in row_spec.sequence[:10])
    terms.append(f"period{len(row_spec.cycle)}")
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


def structural_bonus(query: RetrievalQuery, row_spec: RowSpec) -> tuple[float, str]:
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
    return score, ", ".join(reasons) or "semantic-only"


def rank_hits(row_specs: list[RowSpec], query: RetrievalQuery, channel: str) -> list[RetrievalHit]:
    query_terms = tokenize(query.text)
    hits: list[RetrievalHit] = []
    for row_spec in row_specs:
        semantic_score = cosine_similarity(query_terms, row_terms(row_spec))
        bonus, reason = structural_bonus(query, row_spec) if channel == "hybrid" else (0.0, "semantic-only")
        total = semantic_score + bonus
        hits.append(
            RetrievalHit(
                row_id=row_spec.row_id,
                label=row_spec.label,
                score=round(total, 3),
                channel=channel,
                reason=reason,
                orbit_id=row_spec.terminal_component,
                phase=row_spec.phase_offset,
            )
        )
    hits.sort(key=lambda item: item.score, reverse=True)
    return hits[: query.limit]


def compare_retrieval(row_specs: list[RowSpec], query: RetrievalQuery) -> RetrievalComparison:
    return RetrievalComparison(
        query=query,
        vector_hits=rank_hits(row_specs, query, "vector"),
        hybrid_hits=rank_hits(row_specs, query, "hybrid"),
    )

