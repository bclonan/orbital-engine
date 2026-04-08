import json
from pathlib import Path

from orbit_ai import demo_benchmark_summary, demo_pipeline_output, load_demo_market_dataset, load_demo_prices
from orbit_ai.market_benchmarks import backtest_prices
from orbit_engine import extract_orbit, orbitize_prices


ROOT = Path(__file__).resolve().parents[1]


def test_extract_orbit_matches_demo_sequence():
    sequence = [2, 3, 5, 8, 13, 4, 7, 11, 2, 3, 5, 8, 13, 4, 7, 11]
    result = extract_orbit(sequence)
    assert result == {
        "prefix": [],
        "cycle": [2, 3, 5, 8, 13, 4, 7, 11],
        "cycle_length": 8,
        "tail_start": 0,
        "repetitions": 2,
        "anomaly_score": 0.0,
    }


def test_orbitize_prices_matches_demo_fixture():
    prices = load_demo_prices(ROOT, "ORB8")
    response = orbitize_prices("ORB8", prices)
    assert response.next_state_forecast == 4
    assert response.next_return_band == "soft_up"
    assert response.regime_label == "structured_orbit"
    assert response.extraction.model_dump() == {
        "prefix": [1, 2],
        "cycle": [4, 5, 6, 4, 5, 3, 4, 5],
        "cycle_length": 8,
        "tail_start": 2,
        "repetitions": 8,
        "anomaly_score": 0.0,
    }


def test_backtest_prices_and_benchmark_match_attached_reference():
    dataset = load_demo_market_dataset(ROOT)
    benchmark = demo_benchmark_summary(ROOT)
    reference = json.loads((ROOT / "data" / "demo" / "demo_benchmark_summary.json").read_text(encoding="utf-8"))
    assert benchmark == reference

    result = backtest_prices("ORB8", dataset["ORB8"])
    assert result.best_model == "motif_knn"
    assert result.n_predictions > 0
    assert len(result.scores) == 4


def test_demo_pipeline_output_matches_attached_reference():
    output = demo_pipeline_output(ROOT)
    reference = (ROOT / "data" / "demo" / "demo_pipeline_output.txt").read_text(encoding="utf-8")
    assert output == reference
