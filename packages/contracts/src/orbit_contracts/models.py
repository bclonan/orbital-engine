from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class TerminalType(StrEnum):
    CYCLE = "cycle"
    SINK = "sink"


class DatasetMetadata(BaseModel):
    id: str
    name: str
    description: str
    version: str
    field: int = 19
    row_count: int
    column_count: int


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


class DatasetPayload(BaseModel):
    dataset: DatasetMetadata
    rows: list[SequenceRow]
    retrieval_tasks: list[RetrievalTask] = Field(default_factory=list)
    anomaly_rows: list[AnomalyRow] = Field(default_factory=list)


class OrbitClass(BaseModel):
    id: str
    signature: str
    label: str
    terminal_type: TerminalType
    nodes: list[int]
    member_row_ids: list[str]
    period: int
    feeder_count: int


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


class ReconstructionContract(BaseModel):
    prime: int
    rank: int
    basis_row_ids: list[str]
    basis_rows: list[list[int]]
    coefficients: dict[str, list[int]]
    checksums: dict[str, str]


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


class RetrievalComparison(BaseModel):
    query: RetrievalQuery
    vector_hits: list[RetrievalHit]
    hybrid_hits: list[RetrievalHit]


class BenchmarkMetric(BaseModel):
    name: str
    value: float
    target: float | None = None
    status: str


class BenchmarkReport(BaseModel):
    dataset_id: str
    run_id: str
    metrics: list[BenchmarkMetric]
    notes: list[str] = Field(default_factory=list)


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
