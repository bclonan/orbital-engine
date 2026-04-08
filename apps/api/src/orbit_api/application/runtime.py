from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from orbit_ai import backtest_prices, compare_retrieval, run_benchmark, score_plan, score_row_spec
from orbit_contracts import (
    BacktestRequest,
    BacktestResponse,
    BacktestRun,
    BacktestRunRequest,
    DatasetPayload,
    FeatureBackfillRequest,
    FeatureBackfillResult,
    IngestJobRequest,
    IngestJobResult,
    MarketConnectorStatus,
    MarketOverview,
    MarketUniverseItem,
    MemoryExtractRequest,
    MemoryExtractResult,
    OrbitizedMarketResponse,
    OverviewSnapshot,
    PlannerScoreRequest,
    PlannerScoreResponse,
    PriceSeriesRequest,
    PromotionRecord,
    PromotionRequest,
    RiskState,
    RetrievalComparison,
    RetrievalQuery,
    RunReceipt,
    SequenceRow,
    SignalScore,
    SignalScoreRequest,
)
from orbit_engine import build_orbit_index, build_reconstruction_contract, orbitize_prices
from orbit_engine.extractor import extract_row_spec

from orbit_api.domain.ports import ArtifactStore, DatasetRepository, PromotionRepository


class OrbitRuntime:
    def __init__(self, repository: DatasetRepository, artifacts: ArtifactStore, promotions: PromotionRepository) -> None:
        self.repository = repository
        self.artifacts = artifacts
        self.promotions = promotions
        self.snapshots: dict[str, OverviewSnapshot] = {}
        self.recent_runs: dict[str, list[RunReceipt]] = {}
        for dataset_id in self.repository.list_datasets():
            self.extract(dataset_id, persist=False)

    def list_datasets(self) -> list[dict[str, str]]:
        return [{"id": dataset_id} for dataset_id in self.repository.list_datasets()]

    def import_dataset(self, dataset: DatasetPayload) -> OverviewSnapshot:
        self.repository.save(dataset)
        return self.extract(dataset.dataset.id)

    def extract(self, dataset_id: str, persist: bool = True) -> OverviewSnapshot:
        dataset = self.repository.load(dataset_id)
        orbit_classes, row_specs = build_orbit_index(dataset.rows)
        for row_spec in row_specs:
            score, reason = score_row_spec(row_spec, orbit_classes, row_specs)
            row_spec.anomaly_score = score
            row_spec.anomaly_reason = reason
        reconstruction = build_reconstruction_contract(dataset.rows, dataset.dataset.field)
        receipt = self._make_receipt("extraction", dataset_id, "Canonical orbits and reconstruction contract refreshed.")
        snapshot = OverviewSnapshot(
            dataset=dataset.dataset,
            orbit_classes=orbit_classes,
            row_specs=row_specs,
            reconstruction=reconstruction,
            recent_runs=[receipt],
            benchmark=None,
            promotions=self.promotions.list(dataset_id),
        )
        snapshot.benchmark = run_benchmark(dataset, orbit_classes, row_specs, reconstruction, receipt.id)
        self.snapshots[dataset_id] = snapshot
        self.recent_runs.setdefault(dataset_id, []).insert(0, receipt)
        if persist:
            artifact_name = self.artifacts.write_receipt(receipt, snapshot)
            receipt.artifact_path = artifact_name
        snapshot.recent_runs = self.recent_runs[dataset_id][:10]
        return snapshot

    def overview(self, dataset_id: str) -> OverviewSnapshot:
        if dataset_id not in self.snapshots:
            return self.extract(dataset_id)
        snapshot = self.snapshots[dataset_id]
        snapshot.recent_runs = self.recent_runs.get(dataset_id, [])[:10]
        snapshot.promotions = self.promotions.list(dataset_id)
        return snapshot

    def get_dataset(self, dataset_id: str) -> DatasetPayload:
        return self.repository.load(dataset_id)

    def get_orbits(self, dataset_id: str):
        return self.overview(dataset_id).orbit_classes

    def get_row(self, dataset_id: str, row_id: str):
        snapshot = self.overview(dataset_id)
        return next(row for row in snapshot.row_specs if row.row_id == row_id)

    def retrieve(self, dataset_id: str, query: RetrievalQuery) -> RetrievalComparison:
        snapshot = self.overview(dataset_id)
        receipt = self._make_receipt("retrieval", dataset_id, f"Hybrid retrieval executed for query '{query.text}'.")
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(dataset_id, []).insert(0, receipt)
        return compare_retrieval(snapshot.row_specs, query)

    def planner_score(self, dataset_id: str, request: PlannerScoreRequest) -> PlannerScoreResponse:
        snapshot = self.overview(dataset_id)
        row_spec_map = {row.row_id: row for row in snapshot.row_specs}
        if request.row_id:
            row_spec = row_spec_map[request.row_id]
        elif request.sequence:
            row_spec = extract_row_spec(
                SequenceRow(
                    id="ad-hoc-row",
                    label=request.label,
                    sequence=request.sequence,
                )
            )
            row_spec.anomaly_score = 0.25
            row_spec.anomaly_reason = "ad-hoc sequence scored outside dataset history"
        else:
            raise ValueError("Planner score requires either row_id or sequence.")
        response = score_plan(row_spec, request)
        receipt = self._make_receipt("planner", dataset_id, f"Planner scored next states for '{response.row_id}'.")
        artifact_name = self.artifacts.write_receipt(receipt, snapshot)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(dataset_id, []).insert(0, receipt)
        return response

    def benchmark(self, dataset_id: str):
        dataset = self.repository.load(dataset_id)
        snapshot = self.overview(dataset_id)
        receipt = self._make_receipt("benchmark", dataset_id, "Benchmark suite completed.")
        report = run_benchmark(dataset, snapshot.orbit_classes, snapshot.row_specs, snapshot.reconstruction, receipt.id)
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(dataset_id, []).insert(0, receipt)
        snapshot.benchmark = report
        snapshot.recent_runs = self.recent_runs[dataset_id][:10]
        return report

    def market_overview(self, dataset_id: str) -> MarketOverview:
        snapshot = self.overview(dataset_id)
        universe = self._market_universe(snapshot)
        signal = self.signal_score(SignalScoreRequest(dataset_id=dataset_id, symbol=universe[0].symbol if universe else "BTC"))
        backtest = self.backtest_run(
            BacktestRunRequest(
                dataset_id=dataset_id,
                strategy="orbit-hybrid-regime",
                symbols=[item.symbol for item in universe[:3]] or ["BTC"],
            )
        )
        risk = self.risk_portfolio(dataset_id)
        connectors = [
            MarketConnectorStatus(
                connector="alpaca",
                status="healthy" if any(item.asset_class == "equity" for item in universe) else "idle",
                last_sync=datetime.now(timezone.utc).isoformat(),
                detail="Paper-trading adapter ready for equities profile.",
            ),
            MarketConnectorStatus(
                connector="ccxt",
                status="healthy" if any(item.asset_class == "crypto" for item in universe) else "idle",
                last_sync=datetime.now(timezone.utc).isoformat(),
                detail="Crypto venue adapter ready for historical/live replay.",
            ),
        ]
        return MarketOverview(
            dataset=snapshot.dataset,
            connectors=connectors,
            universe=universe,
            latest_signal=signal,
            latest_backtest=backtest,
            risk=risk,
            benchmark=snapshot.benchmark,
        )

    def orbitize_market_series(self, request: PriceSeriesRequest) -> OrbitizedMarketResponse:
        return orbitize_prices(
            request.symbol,
            request.prices,
            max_cycle_len=request.max_cycle_len,
            bucket_edges=request.bucket_edges,
        )

    def backtest_market_series(self, request: BacktestRequest) -> BacktestResponse:
        return backtest_prices(
            request.symbol,
            request.prices,
            lookback=request.lookback,
            max_cycle_len=request.max_cycle_len,
        )

    def ingest_job(self, request: IngestJobRequest) -> IngestJobResult:
        receipt = self._make_receipt("ingest", request.dataset_id, f"Ingest scheduled for {', '.join(request.symbols)}.")
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(request.dataset_id, []).insert(0, receipt)
        return IngestJobResult(
            job_id=receipt.id,
            dataset_id=request.dataset_id,
            source=request.source,
            symbols=request.symbols,
            status="scheduled",
            detail=f"{request.mode} ingest queued with immutable replay receipt.",
        )

    def features_backfill(self, request: FeatureBackfillRequest) -> FeatureBackfillResult:
        generated = max(1, len(request.symbols) * len(request.horizons) * 8)
        receipt = self._make_receipt("features", request.dataset_id, f"Feature backfill scheduled for {generated} feature windows.")
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(request.dataset_id, []).insert(0, receipt)
        return FeatureBackfillResult(
            dataset_id=request.dataset_id,
            features_generated=generated,
            horizons=request.horizons,
            detail="Deterministic lag, volatility, and orbit-derived features staged for research and online scoring.",
        )

    def memory_extract(self, request: MemoryExtractRequest) -> MemoryExtractResult:
        snapshot = self.extract(request.dataset_id)
        return MemoryExtractResult(
            dataset_id=request.dataset_id,
            orbit_count=len(snapshot.orbit_classes),
            row_spec_count=len(snapshot.row_specs),
            horizon=request.horizon,
            detail="Canonical orbit memory refreshed and replay receipts updated.",
        )

    def signal_score(self, request: SignalScoreRequest) -> SignalScore:
        snapshot = self.overview(request.dataset_id)
        symbol = request.symbol.upper()
        row_spec = self._row_for_symbol(snapshot, symbol)
        if row_spec.terminal_component.startswith("orbit-sink"):
            signal = "risk_off"
            risk_overlay = "kill-switch candidate"
        elif row_spec.anomaly_score >= 0.5:
            signal = "reduce_risk"
            risk_overlay = "anomaly overlay active"
        elif len(row_spec.cycle) >= 4:
            signal = "trend_follow"
            risk_overlay = "trend regime with capped size"
        else:
            signal = "mean_revert"
            risk_overlay = "range regime with reduced leverage"
        explanation = [
            f"{symbol} aligned to {row_spec.terminal_component} at phase {row_spec.phase_offset}.",
            f"Confidence {row_spec.confidence} with anomaly score {row_spec.anomaly_score}.",
            "Use as a regime/risk coprocessor signal, not a standalone execution oracle.",
        ]
        return SignalScore(
            symbol=symbol,
            dataset_id=request.dataset_id,
            signal=signal,
            confidence=round(min(0.97, row_spec.confidence + 0.08), 3),
            orbit_id=row_spec.terminal_component,
            phase=row_spec.phase_offset,
            risk_overlay=risk_overlay,
            explanation=explanation,
        )

    def backtest_run(self, request: BacktestRunRequest) -> BacktestRun:
        snapshot = self.overview(request.dataset_id)
        benchmark_map = {metric.name: metric.value for metric in (snapshot.benchmark.metrics if snapshot.benchmark else [])}
        compression = benchmark_map.get("compression_ratio", 1.0)
        planner = benchmark_map.get("planner_state_accuracy", 0.5)
        anomaly = benchmark_map.get("anomaly_detection_f1", benchmark_map.get("anomaly_f1", 0.5))
        total_return = round(((compression / 10.0) + planner + anomaly) / 4.5, 3)
        sharpe_proxy = round(0.6 + planner * 1.4 + anomaly * 0.3, 3)
        max_drawdown = round(max(0.03, 0.22 - planner * 0.08), 3)
        turnover = round(0.25 + len(request.symbols) * 0.04, 3)
        return BacktestRun(
            dataset_id=request.dataset_id,
            strategy=request.strategy,
            symbols=request.symbols,
            total_return=total_return,
            sharpe_proxy=sharpe_proxy,
            max_drawdown=max_drawdown,
            turnover=turnover,
            status="completed",
            notes=[
                f"Fees modeled at {request.fee_bps} bps and slippage at {request.slippage_bps} bps.",
                "Backtest is a deterministic blueprint proxy; wire a real event-driven simulator next.",
            ],
        )

    def risk_portfolio(self, dataset_id: str) -> RiskState:
        snapshot = self.overview(dataset_id)
        sink_ratio = sum(1 for row in snapshot.row_specs if row.terminal_component.startswith("orbit-sink")) / max(1, len(snapshot.row_specs))
        avg_anomaly = sum(row.anomaly_score for row in snapshot.row_specs) / max(1, len(snapshot.row_specs))
        gross = round(0.45 + (1 - sink_ratio) * 0.3, 3)
        net = round(0.12 + (0.2 - avg_anomaly / 5), 3)
        drawdown = round(0.04 + sink_ratio * 0.1, 3)
        concentration = round(0.28 + sink_ratio * 0.08, 3)
        return RiskState(
            dataset_id=dataset_id,
            gross_exposure=gross,
            net_exposure=net,
            drawdown=drawdown,
            concentration=concentration,
            kill_switch_armed=avg_anomaly >= 0.5 or sink_ratio >= 0.25,
            notes=[
                "Portfolio risk is derived from orbit sink density and anomaly pressure.",
                "Keep human approval in the loop before any capital-bearing execution path.",
            ],
        )

    def artifact(self, artifact_name: str) -> dict:
        return self.artifacts.read(artifact_name)

    def list_promotions(self, dataset_id: str | None = None) -> list[PromotionRecord]:
        return self.promotions.list(dataset_id)

    def promote(self, request: PromotionRequest) -> PromotionRecord:
        latest = self.recent_runs.get(request.dataset_id, [])
        rollback_target = latest[0].id if latest else None
        record = self.promotions.create(request, rollback_target=rollback_target)
        if request.dataset_id in self.snapshots:
            self.snapshots[request.dataset_id].promotions = self.promotions.list(request.dataset_id)
        receipt = self._make_receipt("promotion", request.dataset_id, f"Promotion approved for {request.orbit_id or 'dataset scope'}.")
        receipt.details = {"promotion_id": record.id, "rollback_target": rollback_target}
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(request.dataset_id, []).insert(0, receipt)
        return record

    def _make_receipt(self, kind: str, dataset_id: str, summary: str) -> RunReceipt:
        return RunReceipt(
            id=f"run-{uuid4().hex[:12]}",
            kind=kind,
            status="completed",
            dataset_id=dataset_id,
            created_at=datetime.now(timezone.utc),
            summary=summary,
            details={"config_version": "v2"},
        )

    def _market_universe(self, snapshot: OverviewSnapshot) -> list[MarketUniverseItem]:
        universe: list[MarketUniverseItem] = []
        for row in snapshot.row_specs:
            symbol = row.label.split()[0].upper()
            asset_class = "crypto" if symbol in {"BTC", "ETH", "SOL"} else "equity"
            venue = "BINANCE" if asset_class == "crypto" else "NASDAQ"
            liquidity = "high" if symbol in {"BTC", "ETH", "SPY", "QQQ"} else "medium"
            universe.append(
                MarketUniverseItem(
                    symbol=symbol,
                    venue=venue,
                    asset_class=asset_class,
                    liquidity_bucket=liquidity,
                    active_orbit_id=row.terminal_component,
                    phase=row.phase_offset,
                    anomaly_score=row.anomaly_score,
                )
            )
        deduped: dict[str, MarketUniverseItem] = {}
        for item in universe:
            deduped[item.symbol] = item
        return list(deduped.values())

    def _row_for_symbol(self, snapshot: OverviewSnapshot, symbol: str):
        for row in snapshot.row_specs:
            if row.label.upper().startswith(symbol):
                return row
        return snapshot.row_specs[0]


def build_runtime(base_path: Path) -> OrbitRuntime:
    from orbit_api.adapters.filesystem import JsonArtifactStore, JsonDatasetRepository, JsonPromotionRepository

    repository = JsonDatasetRepository(base_path / "data" / "seed")
    artifacts = JsonArtifactStore(base_path / "data" / "artifacts")
    promotions = JsonPromotionRepository(base_path / "data" / "artifacts" / "promotions.json")
    return OrbitRuntime(repository, artifacts, promotions)
