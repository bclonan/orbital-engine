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


class PluginKind(StrEnum):
    MARKET_DATA = "market_data"
    EXECUTION = "execution"


class PluginAuthMode(StrEnum):
    NONE = "none"
    API_KEY = "api_key"
    CREDENTIALS = "credentials"


class PaperOrderSide(StrEnum):
    BUY = "buy"
    SELL = "sell"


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


class OrbitExtractionRequest(BaseModel):
    sequence: list[int | str] = Field(..., min_length=3)
    max_cycle_len: int = 16


class OrbitExtractionResponse(BaseModel):
    prefix: list[int | str]
    cycle: list[int | str]
    cycle_length: int
    tail_start: int
    repetitions: int
    anomaly_score: float


class MarketBar(BaseModel):
    timestamp: str
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: float


class MarketConnectorStatus(BaseModel):
    connector: str
    status: str
    last_sync: str
    detail: str


class MarketUniverseItem(BaseModel):
    symbol: str
    venue: str
    asset_class: str
    liquidity_bucket: str
    active_orbit_id: str | None = None
    phase: int | None = None
    anomaly_score: float | None = None


class PluginDescriptor(BaseModel):
    id: str
    name: str
    kind: PluginKind
    version: str
    description: str
    auth_mode: PluginAuthMode = PluginAuthMode.NONE
    capabilities: list[str] = Field(default_factory=list)
    default_symbols: list[str] = Field(default_factory=list)
    config_fields: list[str] = Field(default_factory=list)
    sandbox_safe: bool = True


class PluginHealth(BaseModel):
    plugin_id: str
    kind: PluginKind
    status: str
    configured: bool
    detail: str
    last_checked: str


class IngestJobRequest(BaseModel):
    dataset_id: str
    source: str
    symbols: list[str]
    mode: str = "batch"


class IngestJobResult(BaseModel):
    job_id: str
    dataset_id: str
    source: str
    symbols: list[str]
    status: str
    detail: str


class FeatureBackfillRequest(BaseModel):
    dataset_id: str
    symbols: list[str]
    horizons: list[str]


class FeatureBackfillResult(BaseModel):
    dataset_id: str
    features_generated: int
    horizons: list[str]
    detail: str


class PriceSeriesRequest(BaseModel):
    symbol: str = "DEMO"
    prices: list[float] = Field(..., min_length=6)
    max_cycle_len: int = 16
    bucket_edges: list[float] = Field(default_factory=lambda: [-0.03, -0.01, -0.002, 0.002, 0.01, 0.03])


class OrbitizedMarketResponse(BaseModel):
    symbol: str
    states: list[int]
    extraction: OrbitExtractionResponse
    next_state_forecast: int
    next_return_band: str
    regime_label: str


class MarketDataRequest(BaseModel):
    plugin_id: str
    symbols: list[str] = Field(..., min_length=1)
    timeframe: str = "1h"
    limit: int = Field(default=48, ge=8, le=500)


class MemoryExtractRequest(BaseModel):
    dataset_id: str
    symbols: list[str] = Field(default_factory=list)
    horizon: str = "1h"


class MemoryExtractResult(BaseModel):
    dataset_id: str
    orbit_count: int
    row_spec_count: int
    horizon: str
    detail: str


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


class SignalScoreRequest(BaseModel):
    dataset_id: str
    symbol: str
    horizon: str = "1h"
    query: str = "score next regime"


class SignalScore(BaseModel):
    symbol: str
    dataset_id: str
    signal: str
    confidence: float
    orbit_id: str | None
    phase: int | None
    risk_overlay: str
    explanation: list[str] = Field(default_factory=list)


class TerminalAsset(BaseModel):
    symbol: str
    provider_id: str
    timeframe: str
    asset_class: str
    venue: str
    last_price: float
    price_change: float
    price_change_pct: float
    volume: float
    states: list[int]
    cycle: list[int]
    prefix_length: int
    phase: int
    regime_label: str
    next_state_forecast: int
    next_return_band: str
    anomaly_score: float
    compression_ratio: float
    signal: str
    risk_overlay: str
    rationale: list[str] = Field(default_factory=list)
    bars: list[MarketBar] = Field(default_factory=list)


class PaperOrderRequest(BaseModel):
    plugin_id: str = "paper-broker"
    market_plugin_id: str
    symbol: str
    side: PaperOrderSide
    quantity: float = Field(..., gt=0)
    order_type: str = "market"
    timeframe: str = "1h"
    notes: str = ""


class PaperOrderRecord(BaseModel):
    id: str
    plugin_id: str
    market_plugin_id: str
    symbol: str
    side: PaperOrderSide
    quantity: float
    price: float
    notional: float
    status: str
    submitted_at: str
    notes: str = ""


class PaperPosition(BaseModel):
    symbol: str
    quantity: float
    avg_price: float
    market_price: float
    market_value: float
    cost_basis: float
    unrealized_pnl: float
    unrealized_pnl_pct: float


class PaperPortfolio(BaseModel):
    plugin_id: str
    cash: float
    equity: float
    buying_power: float
    realized_pnl: float
    positions: list[PaperPosition] = Field(default_factory=list)
    orders: list[PaperOrderRecord] = Field(default_factory=list)
    updated_at: str
    notes: list[str] = Field(default_factory=list)


class TerminalOverviewRequest(BaseModel):
    market_plugin_id: str = "demo-market-data"
    execution_plugin_id: str = "paper-broker"
    symbols: list[str] = Field(default_factory=list)
    timeframe: str = "1h"
    limit: int = Field(default=48, ge=8, le=500)


class TerminalOverview(BaseModel):
    request: TerminalOverviewRequest
    plugins: list[PluginHealth]
    assets: list[TerminalAsset]
    portfolio: PaperPortfolio
    substrate_notes: list[str] = Field(default_factory=list)


class BacktestRunRequest(BaseModel):
    dataset_id: str
    strategy: str
    symbols: list[str]
    fee_bps: float = 5.0
    slippage_bps: float = 3.0


class BacktestRequest(BaseModel):
    symbol: str = "DEMO"
    prices: list[float] = Field(..., min_length=20)
    lookback: int = 18
    max_cycle_len: int = 16


class ModelScore(BaseModel):
    model: str
    accuracy: float
    coverage: float = 1.0
    notes: str | None = None


class BacktestResponse(BaseModel):
    symbol: str
    n_predictions: int
    scores: list[ModelScore]
    best_model: str
    details: dict[str, dict[str, float]]


class BenchmarkSummary(BaseModel):
    dataset: str
    total_series: int
    horizon: int
    models: list[ModelScore]
    winner: str
    winner_share: float


class BacktestRun(BaseModel):
    dataset_id: str
    strategy: str
    symbols: list[str]
    total_return: float
    sharpe_proxy: float
    max_drawdown: float
    turnover: float
    status: str
    notes: list[str] = Field(default_factory=list)


class RiskState(BaseModel):
    dataset_id: str
    gross_exposure: float
    net_exposure: float
    drawdown: float
    concentration: float
    kill_switch_armed: bool
    notes: list[str] = Field(default_factory=list)


class MarketOverview(BaseModel):
    dataset: DatasetMetadata
    connectors: list[MarketConnectorStatus]
    universe: list[MarketUniverseItem]
    latest_signal: SignalScore
    latest_backtest: BacktestRun
    risk: RiskState
    benchmark: BenchmarkReport | None = None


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
