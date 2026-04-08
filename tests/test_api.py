from fastapi.testclient import TestClient

from orbit_api.main import app


client = TestClient(app)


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
