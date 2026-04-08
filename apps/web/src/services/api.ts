export type OverviewSnapshot = {
  dataset: {
    id: string;
    name: string;
    description: string;
    version: string;
    field: number;
    row_count: number;
    column_count: number;
  };
  orbit_classes: Array<{
    id: string;
    label: string;
    period: number;
    nodes: number[];
    feeder_count: number;
    member_row_ids: string[];
    terminal_type: string;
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
  }>;
  reconstruction: {
    prime: number;
    rank: number;
    basis_row_ids: string[];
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
    metrics: Array<{
      name: string;
      value: number;
      target?: number;
      status: string;
    }>;
    notes: string[];
  } | null;
};

export type RetrievalComparison = {
  vector_hits: Array<{
    row_id: string;
    label: string;
    score: number;
    reason: string;
    orbit_id: string;
    phase: number;
  }>;
  hybrid_hits: Array<{
    row_id: string;
    label: string;
    score: number;
    reason: string;
    orbit_id: string;
    phase: number;
  }>;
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
  datasets: () => request<Array<{ id: string }>>("/datasets"),
  row: (id: string) => request(`/rows/${id}`),
  retrieval: (text: string, limit = 5) =>
    request<RetrievalComparison>("/retrieval/query", {
      method: "POST",
      body: JSON.stringify({ text, limit }),
    }),
  benchmarks: () =>
    request<OverviewSnapshot["benchmark"]>("/benchmarks/run", {
      method: "POST",
    }),
};

