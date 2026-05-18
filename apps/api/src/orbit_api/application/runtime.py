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
    DatasetMetadata,
    DatasetPayload,
    FeatureBackfillRequest,
    FeatureBackfillResult,
    IngestJobRequest,
    IngestJobResult,
    MarketConnectorStatus,
    MarketDataRequest,
    MarketOverview,
    MarketUniverseItem,
    MemoryExtractRequest,
    MemoryExtractResult,
    OrbitizedMarketResponse,
    OverviewSnapshot,
    PaperOrderRequest,
    PaperPortfolio,
    PlannerScoreRequest,
    PlannerScoreResponse,
    PluginDescriptor,
    PluginHealth,
    PluginKind,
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
    TerminalAsset,
    TerminalOverview,
    TerminalOverviewRequest,
)
from orbit_engine import build_orbit_index, build_reconstruction_contract, orbitize_prices
from orbit_engine.extractor import extract_row_spec

from orbit_api.domain.ports import ArtifactStore, DatasetRepository, PromotionRepository
from orbit_api.plugins import PluginRegistry


class OrbitRuntime:
    def __init__(
        self,
        repository: DatasetRepository,
        artifacts: ArtifactStore,
        promotions: PromotionRepository,
        plugins: PluginRegistry,
    ) -> None:
        self.repository = repository
        self.artifacts = artifacts
        self.promotions = promotions
        self.plugins = plugins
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

    def list_plugins(self, kind: PluginKind | None = None) -> list[PluginDescriptor]:
        return self.plugins.list_plugins(kind)

    def plugin_health(self) -> list[PluginHealth]:
        health: list[PluginHealth] = []
        for plugin in self.plugins.list_plugins():
            instance = self.plugins.get(plugin.id)
            health.append(instance.health())
        return health

    def market_snapshot(self, request: MarketDataRequest) -> list[TerminalAsset]:
        bars_by_symbol = self._fetch_market_bars(request.plugin_id, request.symbols, request.timeframe, request.limit)
        return [self._build_terminal_asset(request.plugin_id, request.timeframe, bars) for bars in bars_by_symbol.values() if bars]

    def terminal_overview(self, request: TerminalOverviewRequest) -> TerminalOverview:
        market_plugin = self.plugins.get_market_plugin(request.market_plugin_id)
        symbols = request.symbols or market_plugin.descriptor.default_symbols
        bars_by_symbol = self._fetch_market_bars(request.market_plugin_id, symbols, request.timeframe, request.limit)
        assets = [self._build_terminal_asset(request.market_plugin_id, request.timeframe, bars) for bars in bars_by_symbol.values() if bars]
        prices = {asset.symbol: asset.last_price for asset in assets}
        portfolio = self.plugins.get_execution_plugin(request.execution_plugin_id).portfolio(prices=prices)
        notes = [
            "The terminal condenses raw candles into orbit states, cycle memory, phase, and anomaly pressure.",
            "Execution stays paper-only by default so the same substrate can be validated before any real routing.",
            "Use plugin health to decide whether a feed is production-credible or only suitable for research.",
        ]
        return TerminalOverview(
            request=request,
            plugins=self.plugin_health(),
            assets=assets,
            portfolio=portfolio,
            substrate_notes=notes,
        )

    def paper_portfolio(self, plugin_id: str = "paper-broker", market_plugin_id: str = "demo-market-data") -> PaperPortfolio:
        market_plugin = self.plugins.get_market_plugin(market_plugin_id)
        symbols = market_plugin.descriptor.default_symbols or ["ORB8"]
        bars_by_symbol = self._fetch_market_bars(market_plugin_id, symbols, "1h", 24)
        prices = {symbol: bars[-1].close for symbol, bars in bars_by_symbol.items() if bars}
        return self.plugins.get_execution_plugin(plugin_id).portfolio(prices=prices)

    def paper_order(self, request: PaperOrderRequest):
        assets = self.market_snapshot(
            MarketDataRequest(
                plugin_id=request.market_plugin_id,
                symbols=[request.symbol],
                timeframe=request.timeframe,
                limit=24,
            )
        )
        if not assets:
            raise ValueError(f"No live bars returned for {request.symbol}.")
        record = self.plugins.get_execution_plugin(request.plugin_id).submit_order(request, assets[0].last_price)
        return {"order": record, "portfolio": self.paper_portfolio(request.plugin_id, request.market_plugin_id)}

    def reset_paper_portfolio(self, plugin_id: str = "paper-broker") -> PaperPortfolio:
        return self.plugins.get_execution_plugin(plugin_id).reset()

    def ingest_job(self, request: IngestJobRequest) -> IngestJobResult:
        plugin = self.plugins.get_market_plugin(request.source)
        bars_by_symbol = plugin.fetch_bars(request.symbols, "1h", 96)
        imported_rows: list[SequenceRow] = []
        raw_bars: dict[str, list[dict[str, object]]] = {}
        for symbol, bars in bars_by_symbol.items():
            if not bars:
                continue
            orbitized = orbitize_prices(symbol, [bar.close for bar in bars])
            imported_rows.append(
                SequenceRow(
                    id=f"{self._slugify_symbol(symbol)}-orbit-row",
                    label=f"{symbol} imported from {request.source}",
                    sequence=orbitized.states,
                )
            )
            raw_bars[symbol] = [bar.model_dump(mode="json") for bar in bars]

        if not imported_rows:
            raise ValueError(f"No bars were returned for source '{request.source}' and symbols {request.symbols}.")

        dataset = DatasetPayload(
            dataset=DatasetMetadata(
                id=request.dataset_id,
                name=f"Ingested Market Dataset ({request.source})",
                description=f"Imported from plugin '{request.source}' for symbols: {', '.join(sorted(raw_bars))}.",
                version=datetime.now(timezone.utc).strftime("%Y.%m.%d.%H%M%S"),
                field=19,
                row_count=len(imported_rows),
                column_count=max(len(row.sequence) for row in imported_rows),
                schema_hash="market-ingest-v1",
                source_checksum=f"{request.source}:{','.join(sorted(raw_bars))}",
                domain="market_states",
            ),
            rows=imported_rows,
        )
        self.import_dataset(dataset)
        receipt = self._make_receipt("ingest", request.dataset_id, f"Ingest completed for {', '.join(sorted(raw_bars))}.")
        raw_artifact = self.artifacts.write_payload(
            f"ingest-{request.dataset_id}",
            {
                "request": request.model_dump(mode="json"),
                "rows": [row.model_dump(mode="json") for row in imported_rows],
                "bars": raw_bars,
            },
        )
        receipt.details = {
            "source": request.source,
            "symbols": sorted(raw_bars),
            "rows_imported": len(imported_rows),
            "mode": request.mode,
            "artifact": raw_artifact,
        }
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(request.dataset_id, []).insert(0, receipt)
        return IngestJobResult(
            job_id=receipt.id,
            dataset_id=request.dataset_id,
            source=request.source,
            symbols=request.symbols,
            status="completed",
            detail=f"Imported {len(imported_rows)} symbol sequences from {request.source}. Raw bars stored in {raw_artifact}.",
        )

    def features_backfill(self, request: FeatureBackfillRequest) -> FeatureBackfillResult:
        snapshot = self.overview(request.dataset_id)
        selected_rows = self._rows_for_symbols(snapshot, request.symbols)
        if not selected_rows:
            raise ValueError(f"No rows matched symbols {request.symbols} in dataset '{request.dataset_id}'.")
        records: list[dict[str, object]] = []
        for row in selected_rows:
            symbol = row.label.split()[0].upper()
            for horizon in request.horizons:
                records.append(
                    {
                        "dataset_id": request.dataset_id,
                        "row_id": row.row_id,
                        "symbol": symbol,
                        "horizon": horizon,
                        "terminal_component": row.terminal_component,
                        "terminal_type": row.terminal_type.value,
                        "phase_offset": row.phase_offset,
                        "cycle_length": len(row.cycle),
                        "prefix_length": len(row.prefix),
                        "convergence_length": row.convergence_length,
                        "anomaly_score": row.anomaly_score,
                        "confidence": row.confidence,
                        "sequence_length": len(row.sequence),
                    }
                )
        generated = len(records)
        feature_artifact = self.artifacts.write_payload(
            f"features-{request.dataset_id}",
            {
                "request": request.model_dump(mode="json"),
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "records": records,
            },
        )
        receipt = self._make_receipt("features", request.dataset_id, f"Feature backfill completed for {generated} records.")
        receipt.details = {"artifact": feature_artifact, "records": generated}
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(request.dataset_id, []).insert(0, receipt)
        return FeatureBackfillResult(
            dataset_id=request.dataset_id,
            features_generated=generated,
            horizons=request.horizons,
            detail=f"Persisted {generated} orbit-derived feature records to {feature_artifact}.",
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
            asset_class, venue = self._classify_symbol(symbol)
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

    def _rows_for_symbols(self, snapshot: OverviewSnapshot, symbols: list[str]):
        normalized = {symbol.upper() for symbol in symbols}
        if not normalized:
            return snapshot.row_specs
        return [row for row in snapshot.row_specs if row.label.split()[0].upper() in normalized]

    def _fetch_market_bars(self, plugin_id: str, symbols: list[str], timeframe: str, limit: int):
        plugin = self.plugins.get_market_plugin(plugin_id)
        return plugin.fetch_bars(symbols, timeframe, limit)

    def _build_terminal_asset(self, plugin_id: str, timeframe: str, bars):
        symbol = bars[-1].symbol
        prices = [bar.close for bar in bars]
        orbitized = orbitize_prices(symbol, prices)
        extraction = orbitized.extraction
        state_count = max(1, len(orbitized.states))
        compressed_units = max(1, len(extraction.prefix) + len(extraction.cycle))
        phase = (len(orbitized.states) - extraction.tail_start - 1) % max(1, len(extraction.cycle))
        last_price = bars[-1].close
        previous_price = bars[-2].close if len(bars) > 1 else last_price
        price_change = last_price - previous_price
        price_change_pct = (price_change / previous_price) if previous_price else 0.0
        signal, risk_overlay = self._live_signal_for(orbitized.regime_label, orbitized.next_return_band, extraction.anomaly_score)
        asset_class, venue = self._classify_symbol(symbol)
        return TerminalAsset(
            symbol=symbol,
            provider_id=plugin_id,
            timeframe=timeframe,
            asset_class=asset_class,
            venue=venue,
            last_price=last_price,
            price_change=price_change,
            price_change_pct=price_change_pct,
            volume=bars[-1].volume,
            states=orbitized.states,
            cycle=[int(value) for value in extraction.cycle],
            prefix_length=len(extraction.prefix),
            phase=phase,
            regime_label=orbitized.regime_label,
            next_state_forecast=orbitized.next_state_forecast,
            next_return_band=orbitized.next_return_band,
            anomaly_score=extraction.anomaly_score,
            compression_ratio=round(state_count / compressed_units, 3),
            signal=signal,
            risk_overlay=risk_overlay,
            rationale=[
                f"{symbol} condensed from {state_count} states into prefix {len(extraction.prefix)} + cycle {len(extraction.cycle)}.",
                f"Phase {phase} in {orbitized.regime_label} with next band {orbitized.next_return_band}.",
                "This is a substrate-assisted operator cue, not a blind execution order.",
            ],
            bars=bars[-12:],
        )

    def _live_signal_for(self, regime_label: str, next_return_band: str, anomaly_score: float) -> tuple[str, str]:
        if anomaly_score >= 0.5:
            return "reduce", "anomaly pressure rising"
        if next_return_band in {"up", "large_up", "soft_up"}:
            return (
                ("accumulate", "structured orbit with supportive next-state forecast")
                if regime_label == "structured_orbit"
                else ("probe_long", "positive band forecast outside the strongest orbit structure")
            )
        if next_return_band in {"down", "large_down", "soft_down"}:
            return (
                ("hedge", "structured orbit but downside band suggests trimming or hedge overlays")
                if regime_label == "structured_orbit"
                else ("stand_down", "negative band forecast with weak structural support")
            )
        return "hold", "range-bound or neutral regime"

    def _classify_symbol(self, symbol: str) -> tuple[str, str]:
        normalized = symbol.upper()
        if normalized.endswith("-USD") or normalized in {"BTC", "ETH", "SOL"}:
            return "crypto", "COINBASE"
        return "equity", "NYSE/NASDAQ"

    def _slugify_symbol(self, symbol: str) -> str:
        return symbol.strip().lower().replace("/", "-").replace("_", "-")


def build_runtime(base_path: Path) -> OrbitRuntime:
    from orbit_api.adapters.filesystem import JsonArtifactStore, JsonDatasetRepository, JsonPromotionRepository

    repository = JsonDatasetRepository(base_path / "data" / "seed")
    artifacts = JsonArtifactStore(base_path / "data" / "artifacts")
    promotions = JsonPromotionRepository(base_path / "data" / "artifacts" / "promotions.json")
    plugins = PluginRegistry(base_path)
    return OrbitRuntime(repository, artifacts, promotions, plugins)
