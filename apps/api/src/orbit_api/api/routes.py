from __future__ import annotations

from fastapi import APIRouter, HTTPException

from orbit_contracts import (
    BacktestRequest,
    BacktestRunRequest,
    DatasetPayload,
    FeatureBackfillRequest,
    IngestJobRequest,
    MarketDataRequest,
    MemoryExtractRequest,
    PaperOrderRequest,
    PlannerScoreRequest,
    PriceSeriesRequest,
    PromotionRequest,
    PluginKind,
    RetrievalQuery,
    SignalScoreRequest,
    TerminalOverviewRequest,
)

from orbit_api.config import get_config
from orbit_api.main import runtime

router = APIRouter()
CONFIG = get_config()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/overview")
def overview(dataset_id: str = CONFIG.default_dataset):
    return runtime.overview(dataset_id)


@router.get("/markets/overview")
def market_overview(dataset_id: str = CONFIG.markets_dataset):
    return runtime.market_overview(dataset_id)


@router.post("/markets/orbitize")
def orbitize_market_series(request: PriceSeriesRequest):
    return runtime.orbitize_market_series(request)


@router.post("/markets/backtest")
def backtest_market_series(request: BacktestRequest):
    return runtime.backtest_market_series(request)


@router.post("/markets/live")
def market_snapshot(request: MarketDataRequest):
    try:
        return runtime.market_snapshot(request)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/plugins")
def list_plugins(kind: PluginKind | None = None):
    return runtime.list_plugins(kind)


@router.get("/plugins/health")
def plugin_health():
    return runtime.plugin_health()


@router.post("/terminal/overview")
def terminal_overview(request: TerminalOverviewRequest):
    try:
        return runtime.terminal_overview(request)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/paper/portfolio")
def paper_portfolio(plugin_id: str = "paper-broker", market_plugin_id: str = "demo-market-data"):
    try:
        return runtime.paper_portfolio(plugin_id, market_plugin_id)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/paper/orders")
def paper_order(request: PaperOrderRequest):
    try:
        return runtime.paper_order(request)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/paper/reset")
def reset_paper_portfolio(plugin_id: str = "paper-broker"):
    try:
        return runtime.reset_paper_portfolio(plugin_id)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/datasets")
def list_datasets():
    return runtime.list_datasets()


@router.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: str):
    return runtime.get_dataset(dataset_id)


@router.post("/datasets/import")
def import_dataset(payload: DatasetPayload):
    return runtime.import_dataset(payload)


@router.post("/runs/extract")
def run_extract(dataset_id: str = CONFIG.default_dataset):
    return runtime.extract(dataset_id)


@router.post("/ingest/jobs")
def create_ingest_job(request: IngestJobRequest):
    try:
        return runtime.ingest_job(request)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/features/backfill")
def features_backfill(request: FeatureBackfillRequest):
    try:
        return runtime.features_backfill(request)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/memory/extract")
def memory_extract(request: MemoryExtractRequest):
    return runtime.memory_extract(request)


@router.get("/orbits")
def get_orbits(dataset_id: str = CONFIG.default_dataset):
    return runtime.get_orbits(dataset_id)


@router.get("/rows/{row_id}")
def get_row(row_id: str, dataset_id: str = CONFIG.default_dataset):
    try:
        return runtime.get_row(dataset_id, row_id)
    except StopIteration as exc:
        raise HTTPException(status_code=404, detail="Row not found") from exc


@router.post("/retrieval/query")
def retrieval_query(query: RetrievalQuery, dataset_id: str = CONFIG.default_dataset):
    return runtime.retrieve(dataset_id, query)


@router.post("/benchmarks/run")
def run_benchmarks(dataset_id: str = CONFIG.default_dataset):
    return runtime.benchmark(dataset_id)


@router.post("/signals/score")
def signal_score(request: SignalScoreRequest):
    return runtime.signal_score(request)


@router.post("/backtests/run")
def run_backtest(request: BacktestRunRequest):
    return runtime.backtest_run(request)


@router.get("/risk/portfolio")
def get_risk_portfolio(dataset_id: str = CONFIG.markets_dataset):
    return runtime.risk_portfolio(dataset_id)


@router.post("/planner/score")
def planner_score(request: PlannerScoreRequest, dataset_id: str = CONFIG.default_dataset):
    try:
        return runtime.planner_score(dataset_id, request)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/promotions")
def list_promotions(dataset_id: str | None = CONFIG.default_dataset):
    return runtime.list_promotions(dataset_id)


@router.post("/promotions")
def promote(request: PromotionRequest):
    return runtime.promote(request)


@router.get("/runs/{artifact_name}/artifacts")
def get_artifact(artifact_name: str):
    try:
        return runtime.artifact(artifact_name)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
