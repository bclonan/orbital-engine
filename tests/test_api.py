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
