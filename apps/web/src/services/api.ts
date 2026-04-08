export type OverviewSnapshot = {
  dataset: {
    id: string;
    name: string;
    description: string;
    version: string;
    field: number;
    row_count: number;
    column_count: number;
    schema_hash?: string;
    source_checksum?: string;
    domain: string;
  };
  orbit_classes: Array<{
    id: string;
    label: string;
    period: number;
    nodes: number[];
    feeder_count: number;
    member_row_ids: string[];
    terminal_type: string;
    confidence: number;
  }>;
  row_specs: Array<{
    row_id: string;
    label: string;
    prefix: number[];
    cycle: number[];
    phase_offset: number;
    convergence_length: number;
    anomaly_score: number;
    anomaly_reason: string;
    terminal_component: string;
    confidence: number;
    sequence: number[];
  }>;
  reconstruction: {
    prime: number;
    rank: number;
    basis_row_ids: string[];
    coverage: number;
  };
  recent_runs: Array<{
    id: string;
    kind: string;
    status: string;
    summary: string;
    created_at: string;
    artifact_path?: string;
  }>;
  benchmark: {
    suite_name: string;
    metrics: Array<{
      name: string;
      value: number;
      target?: number;
      status: string;
      detail: string;
    }>;
    scorecards: Array<{
      family: string;
      retrieval_precision: number;
      avg_latency_ms: number;
      notes: string[];
    }>;
    notes: string[];
  } | null;
  promotions: Array<{
    id: string;
    dataset_id: string;
    orbit_id?: string;
    status: string;
    note: string;
    approved_by: string;
    created_at: string;
    rollback_target?: string;
  }>;
};

export type RetrievalComparison = {
  channels: Array<{
    family: string;
    latency_ms: number;
    notes: string[];
    hits: Array<{
      row_id: string;
      label: string;
      score: number;
      reason: string;
      orbit_id: string;
      phase: number;
    }>;
  }>;
};

export type PlannerScoreResponse = {
  row_id: string;
  orbit_id: string;
  sink_risk: number;
  anomaly_score: number;
  reasoning: string[];
  candidates: Array<{
    next_state: number;
    score: number;
    reason: string;
  }>;
};

export type PromotionRecord = OverviewSnapshot["promotions"][number];

export type MarketOverview = {
  dataset: OverviewSnapshot["dataset"];
  connectors: Array<{
    connector: string;
    status: string;
    last_sync: string;
    detail: string;
  }>;
  universe: Array<{
    symbol: string;
    venue: string;
    asset_class: string;
    liquidity_bucket: string;
    active_orbit_id?: string;
    phase?: number;
    anomaly_score?: number;
  }>;
  latest_signal: {
    symbol: string;
    dataset_id: string;
    signal: string;
    confidence: number;
    orbit_id?: string;
    phase?: number;
    risk_overlay: string;
    explanation: string[];
  };
  latest_backtest: {
    dataset_id: string;
    strategy: string;
    symbols: string[];
    total_return: number;
    sharpe_proxy: number;
    max_drawdown: number;
    turnover: number;
    status: string;
    notes: string[];
  };
  risk: {
    dataset_id: string;
    gross_exposure: number;
    net_exposure: number;
    drawdown: number;
    concentration: number;
    kill_switch_armed: boolean;
    notes: string[];
  };
  benchmark: OverviewSnapshot["benchmark"];
};

export type SignalScore = MarketOverview["latest_signal"];
export type BacktestRun = MarketOverview["latest_backtest"];
export type RiskState = MarketOverview["risk"];
export type IngestJobResult = {
  job_id: string;
  dataset_id: string;
  source: string;
  symbols: string[];
  status: string;
  detail: string;
};
export type FeatureBackfillResult = {
  dataset_id: string;
  features_generated: number;
  horizons: string[];
  detail: string;
};
export type MemoryExtractResult = {
  dataset_id: string;
  orbit_count: number;
  row_spec_count: number;
  horizon: string;
  detail: string;
};

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
    },
    ...init,
  });
  if (!response.ok) {
    throw new Error(`Request failed for ${path}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  overview: () => request<OverviewSnapshot>("/overview"),
  marketOverview: () => request<MarketOverview>("/markets/overview"),
  datasets: () => request<Array<{ id: string }>>("/datasets"),
  row: (id: string) => request(`/rows/${id}`),
  retrieval: (text: string, limit = 5) =>
    request<RetrievalComparison>("/retrieval/query", {
      method: "POST",
      body: JSON.stringify({ text, limit }),
    }),
  planner: (rowId: string) =>
    request<PlannerScoreResponse>("/planner/score", {
      method: "POST",
      body: JSON.stringify({ row_id: rowId }),
    }),
  benchmarks: () =>
    request<OverviewSnapshot["benchmark"]>("/benchmarks/run", {
      method: "POST",
    }),
  signalScore: (datasetId: string, symbol: string, horizon = "1h") =>
    request<SignalScore>("/signals/score", {
      method: "POST",
      body: JSON.stringify({ dataset_id: datasetId, symbol, horizon }),
    }),
  backtestRun: (datasetId: string, strategy: string, symbols: string[]) =>
    request<BacktestRun>("/backtests/run", {
      method: "POST",
      body: JSON.stringify({ dataset_id: datasetId, strategy, symbols }),
    }),
  riskState: (datasetId = "market-regime-traces") =>
    request<RiskState>(`/risk/portfolio?dataset_id=${datasetId}`),
  ingestJob: (datasetId: string, source: string, symbols: string[]) =>
    request<IngestJobResult>("/ingest/jobs", {
      method: "POST",
      body: JSON.stringify({ dataset_id: datasetId, source, symbols }),
    }),
  featureBackfill: (datasetId: string, symbols: string[], horizons: string[]) =>
    request<FeatureBackfillResult>("/features/backfill", {
      method: "POST",
      body: JSON.stringify({ dataset_id: datasetId, symbols, horizons }),
    }),
  memoryExtract: (datasetId: string, symbols: string[], horizon: string) =>
    request<MemoryExtractResult>("/memory/extract", {
      method: "POST",
      body: JSON.stringify({ dataset_id: datasetId, symbols, horizon }),
    }),
  promotions: () => request<PromotionRecord[]>("/promotions"),
  promote: (datasetId: string, orbitId: string | null, note: string) =>
    request<PromotionRecord>("/promotions", {
      method: "POST",
      body: JSON.stringify({
        dataset_id: datasetId,
        orbit_id: orbitId,
        note,
      }),
    }),
};
