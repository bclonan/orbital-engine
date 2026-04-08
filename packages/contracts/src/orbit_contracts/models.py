from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class TerminalType(StrEnum):
    CYCLE = "cycle"
    SINK = "sink"


class BaselineFamily(StrEnum):
    VECTOR = "vector"
    GRAPH = "graph"
    MEMORY = "memory"
    HYBRID = "hybrid"


class DatasetMetadata(BaseModel):
    id: str
    name: str
    description: str
    version: str
    field: int = 19
    row_count: int
    column_count: int
    schema_hash: str | None = None
    source_checksum: str | None = None
    domain: str = "structured-traces"


class SequenceRow(BaseModel):
    id: str
    label: str
    sequence: list[int]


class RetrievalTask(BaseModel):
    id: str
    text: str
    expected_row_ids: list[str]


class AnomalyRow(BaseModel):
    id: str
    label: str
    sequence: list[int]
    expected_type: str


class PlannerTask(BaseModel):
    id: str
    row_id: str
    expected_next_state: int
    expected_sink_risk_max: float | None = None


class DatasetPayload(BaseModel):
    dataset: DatasetMetadata
    rows: list[SequenceRow]
    retrieval_tasks: list[RetrievalTask] = Field(default_factory=list)
    anomaly_rows: list[AnomalyRow] = Field(default_factory=list)
    planner_tasks: list[PlannerTask] = Field(default_factory=list)


class OrbitClass(BaseModel):
    id: str
    signature: str
    label: str
    terminal_type: TerminalType
    nodes: list[int]
    member_row_ids: list[str]
    period: int
    feeder_count: int
    confidence: float = 0.0


class RowSpec(BaseModel):
    row_id: str
    label: str
    sequence: list[int]
    prefix: list[int]
    terminal_component: str
    terminal_type: TerminalType
    cycle: list[int]
    phase_offset: int
    convergence_length: int
    anomaly_score: float = 0.0
    anomaly_reason: str = "within orbit band"
    confidence: float = 0.0


class ReconstructionContract(BaseModel):
    prime: int
    rank: int
    basis_row_ids: list[str]
    basis_rows: list[list[int]]
    coefficients: dict[str, list[int]]
    checksums: dict[str, str]
    coverage: float = 1.0


class RetrievalQuery(BaseModel):
    text: str = ""
    orbit_id: str | None = None
    phase: int | None = None
    limit: int = 5


class RetrievalHit(BaseModel):
    row_id: str
    label: str
    score: float
    channel: str
    reason: str
    orbit_id: str
    phase: int


class RetrievalChannelResult(BaseModel):
    family: BaselineFamily
    hits: list[RetrievalHit]
    latency_ms: float
    notes: list[str] = Field(default_factory=list)


class RetrievalComparison(BaseModel):
    query: RetrievalQuery
    channels: list[RetrievalChannelResult]


class BenchmarkMetric(BaseModel):
    name: str
    value: float
    target: float | None = None
    status: str
    detail: str = ""


class BaselineScorecard(BaseModel):
    family: BaselineFamily
    retrieval_precision: float
    avg_latency_ms: float
    notes: list[str] = Field(default_factory=list)


class BenchmarkReport(BaseModel):
    dataset_id: str
    run_id: str
    suite_name: str = "OrbitBench"
    metrics: list[BenchmarkMetric]
    scorecards: list[BaselineScorecard] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class PlannerScoreRequest(BaseModel):
    row_id: str | None = None
    sequence: list[int] | None = None
    label: str = "ad-hoc"
    steps: int = 3


class PlannerCandidate(BaseModel):
    next_state: int
    score: float
    reason: str


class PlannerScoreResponse(BaseModel):
    row_id: str
    orbit_id: str
    sink_risk: float
    anomaly_score: float
    candidates: list[PlannerCandidate]
    reasoning: list[str] = Field(default_factory=list)


class PromotionRequest(BaseModel):
    dataset_id: str
    orbit_id: str | None = None
    note: str
    approved_by: str = "local-operator"


class PromotionRecord(BaseModel):
    id: str
    dataset_id: str
    orbit_id: str | None = None
    status: str
    note: str
    approved_by: str
    created_at: datetime
    rollback_target: str | None = None


class RunReceipt(BaseModel):
    id: str
    kind: str
    status: str
    dataset_id: str
    created_at: datetime
    summary: str
    artifact_path: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class OverviewSnapshot(BaseModel):
    dataset: DatasetMetadata
    orbit_classes: list[OrbitClass]
    row_specs: list[RowSpec]
    reconstruction: ReconstructionContract
    recent_runs: list[RunReceipt]
    benchmark: BenchmarkReport | None = None
    promotions: list[PromotionRecord] = Field(default_factory=list)
