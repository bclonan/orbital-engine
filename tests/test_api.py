from pathlib import Path

from fastapi.testclient import TestClient

from orbit_api.main import app


client = TestClient(app)


def load_demo_prices(symbol: str = "ORB8") -> list[float]:
    path = Path(__file__).resolve().parents[1] / "data" / "demo" / "market_prices.csv"
    prices: list[float] = []
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        row_symbol, _, price = line.split(",")
        if row_symbol == symbol:
            prices.append(float(price))
    return prices


def test_overview_endpoint_works():
    response = client.get("/overview")
    assert response.status_code == 200
    payload = response.json()
    assert payload["dataset"]["id"] == "reference-orbit-sequences"
    assert len(payload["orbit_classes"]) == 3


def test_retrieval_endpoint_returns_comparison():
    response = client.post("/retrieval/query", json={"text": "find 8 cycle rows", "limit": 3})
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["channels"]) == 4
    families = {channel["family"] for channel in payload["channels"]}
    assert families == {"vector", "graph", "memory", "hybrid"}


def test_planner_endpoint_returns_candidates():
    response = client.post("/planner/score", json={"row_id": "row-01"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["candidates"][0]["next_state"] == 7
    assert payload["sink_risk"] < 0.5


def test_promotions_endpoint_records_approval():
    response = client.post(
        "/promotions",
        json={
            "dataset_id": "reference-orbit-sequences",
            "orbit_id": "orbit-c8-2-3-5-8-13-4-12-7",
            "note": "Benchmark-backed promotion",
        },
    )
    assert response.status_code == 200
    listing = client.get("/promotions")
    assert listing.status_code == 200
    assert any(item["note"] == "Benchmark-backed promotion" for item in listing.json())


def test_market_overview_endpoint_returns_markets_profile():
    response = client.get("/markets/overview")
    assert response.status_code == 200
    payload = response.json()
    assert payload["dataset"]["id"] == "market-regime-traces"
    assert len(payload["connectors"]) >= 1
    assert len(payload["universe"]) >= 3


def test_markets_signal_and_backtest_endpoints_work():
    signal = client.post(
        "/signals/score",
        json={"dataset_id": "market-regime-traces", "symbol": "BTC", "horizon": "1h"},
    )
    assert signal.status_code == 200
    assert signal.json()["symbol"] == "BTC"

    backtest = client.post(
        "/backtests/run",
        json={
            "dataset_id": "market-regime-traces",
            "strategy": "orbit-hybrid-regime",
            "symbols": ["BTC", "SPY"],
        },
    )
    assert backtest.status_code == 200
    assert backtest.json()["status"] == "completed"


def test_direct_market_orbitize_and_backtest_endpoints_work():
    prices = load_demo_prices()

    orbitize = client.post("/markets/orbitize", json={"symbol": "ORB8", "prices": prices})
    assert orbitize.status_code == 200
    orbitized = orbitize.json()
    assert orbitized["next_state_forecast"] == 4
    assert orbitized["regime_label"] == "structured_orbit"

    backtest = client.post("/markets/backtest", json={"symbol": "ORB8", "prices": prices, "lookback": 18})
    assert backtest.status_code == 200
    payload = backtest.json()
    assert payload["best_model"] == "motif_knn"
    assert len(payload["scores"]) == 4


def test_plugins_and_terminal_endpoints_work():
    plugins = client.get("/plugins")
    assert plugins.status_code == 200
    plugin_ids = {item["id"] for item in plugins.json()}
    assert {"demo-market-data", "paper-broker"}.issubset(plugin_ids)

    terminal = client.post(
        "/terminal/overview",
        json={
            "market_plugin_id": "demo-market-data",
            "execution_plugin_id": "paper-broker",
            "symbols": ["ORB8", "HYBRID"],
            "timeframe": "1h",
            "limit": 24,
        },
    )
    assert terminal.status_code == 200
    payload = terminal.json()
    assert len(payload["assets"]) == 2
    assert payload["portfolio"]["plugin_id"] == "paper-broker"


def test_paper_order_flow_updates_portfolio():
    reset = client.post("/paper/reset")
    assert reset.status_code == 200
    assert reset.json()["cash"] == 100000.0

    order = client.post(
        "/paper/orders",
        json={
            "plugin_id": "paper-broker",
            "market_plugin_id": "demo-market-data",
            "symbol": "ORB8",
            "side": "buy",
            "quantity": 1,
            "timeframe": "1h",
            "notes": "test order",
        },
    )
    assert order.status_code == 200
    payload = order.json()
    assert payload["order"]["status"] == "filled"
    assert any(position["symbol"] == "ORB8" for position in payload["portfolio"]["positions"])


def test_ingest_job_imports_live_dataset_snapshot():
    generated_path = Path(__file__).resolve().parents[1] / "data" / "seed" / "market-regime-traces-live-test.json"
    generated_path.unlink(missing_ok=True)
    response = client.post(
        "/ingest/jobs",
        json={
            "dataset_id": "market-regime-traces-live-test",
            "source": "demo-market-data",
            "symbols": ["ORB8", "HYBRID"],
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"

    dataset = client.get("/datasets/market-regime-traces-live-test")
    assert dataset.status_code == 200
    dataset_payload = dataset.json()
    assert dataset_payload["dataset"]["id"] == "market-regime-traces-live-test"
    assert len(dataset_payload["rows"]) == 2
    generated_path.unlink(missing_ok=True)


def test_feature_backfill_persists_real_feature_count():
    response = client.post(
        "/features/backfill",
        json={
            "dataset_id": "market-regime-traces",
            "symbols": ["BTC", "ETH"],
            "horizons": ["1h", "1d"],
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["features_generated"] >= 4
    assert "Persisted" in payload["detail"]
