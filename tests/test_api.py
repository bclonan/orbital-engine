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
    assert len(payload["hybrid_hits"]) == 3
    assert payload["hybrid_hits"][0]["score"] >= payload["vector_hits"][0]["score"]

