# Markets Execution Blueprint

## Purpose

This document operationalizes Orbit-AI as a markets and prediction coprocessor.

The correct positioning is:

- regime memory
- stateful anomaly detection
- replayable external memory for recurring market states
- hybrid signal and risk context for research and paper trading

The incorrect positioning is:

- standalone alpha oracle
- guaranteed price predictor
- replacement for strong forecasting baselines

## Repo Delivery Mapping

The blueprint now maps to concrete repo assets.

### Data and research inputs

- [market-regime-traces.json](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/data/seed/market-regime-traces.json)
- [real-agent-traces.json](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/data/seed/real-agent-traces.json)
- [workflow-remediation-traces.json](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/data/seed/workflow-remediation-traces.json)

### Runtime services

- [runtime.py](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/apps/api/src/orbit_api/application/runtime.py)
- [routes.py](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/apps/api/src/orbit_api/api/routes.py)

Added execution-facing endpoints:

- `GET /markets/overview`
- `POST /ingest/jobs`
- `POST /features/backfill`
- `POST /memory/extract`
- `POST /signals/score`
- `POST /backtests/run`
- `GET /risk/portfolio`

### Markets operator surfaces

- [MarketsView.vue](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/apps/web/src/views/MarketsView.vue)
- [BacktestsView.vue](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/apps/web/src/views/BacktestsView.vue)
- [RiskView.vue](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/apps/web/src/views/RiskView.vue)

### Validation and proving

- [validation-program.md](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/docs/validation-program.md)
- [validation-gates.yaml](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/benchmarks/validation-gates.yaml)
- [experiment-matrix.yaml](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/benchmarks/experiment-matrix.yaml)
- [run-evals.ps1](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/scripts/run-evals.ps1)
- [prove-or-kill.ps1](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/scripts/prove-or-kill.ps1)

## Production Architecture

### Layer 1: Ingest and normalization

Target role:

- historical bars
- live bars / trades
- connector health
- immutable replay receipts

Current repo state:

- blueprint-level ingest endpoint and receipt generation are implemented
- live external connectors are represented as adapter-ready stubs through the market overview

Next production step:

- plug `Polygon` / `Alpaca` / `CCXT` adapters into the ingest path

### Layer 2: Canonical time and orbit memory

Target role:

- align incoming states
- extract regimes, feeders, sinks, and phase
- persist canonical state objects

Current repo state:

- deterministic orbit extraction and replay contracts are already in place
- markets profile is driven by seed regime traces

Next production step:

- ingest real OHLCV/event windows and encode them into sequence/state traces

### Layer 3: Feature and signal layer

Target role:

- combine orbit features with traditional market features
- compile lag, volatility, spread, and cross-asset features
- score signals with risk overlays

Current repo state:

- feature backfill and signal scoring endpoints exist
- signal output includes orbit, phase, confidence, and risk overlay

Next production step:

- replace deterministic feature counts with real feature generation and online/offline feature store integration

### Layer 4: Backtest and risk

Target role:

- evaluate cost-aware strategies
- prevent false wins caused by fees or slippage blindness
- enforce paper/live risk gates

Current repo state:

- backtest and risk endpoints are implemented as deterministic blueprint proxies

Next production step:

- connect a true event-driven simulator and portfolio engine

### Layer 5: Operator console

Target role:

- research workbench
- orbit explorer
- benchmark arena
- backtest studio
- portfolio/risk cockpit
- governance

Current repo state:

- all of those surfaces now exist in lightweight form across the Vue app

## Correct Use In Markets

- Use orbit memory to classify market regimes and recurring transitions.
- Use it to reduce context burden and improve operator explanation.
- Use it as a sidecar to stronger forecasting baselines and risk controls.
- Require walk-forward evaluation, fees, slippage, and paper-trading before any live use.

## Wrong Use In Markets

- using orbit class alone as a trade entry trigger
- claiming exact price prediction
- ignoring execution drag
- skipping paper trading
- treating synthetic wins as production evidence

## Required Next Production Integrations

1. real market data adapters
2. real event-driven backtesting
3. feature store integration
4. live/paper execution adapters
5. shadow-mode deployment and live-paper drift monitoring
