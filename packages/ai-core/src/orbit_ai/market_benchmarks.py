from __future__ import annotations

from collections import Counter

from orbit_contracts import BacktestResponse, BenchmarkSummary, ModelScore
from orbit_engine import bucketize_returns, extract_orbit, pct_returns


def predict_last_state(history: list[int]) -> int:
    return history[-1]


def predict_majority_window(history: list[int], window: int = 8) -> int:
    counter = Counter(history[-window:])
    return counter.most_common(1)[0][0]


def predict_motif_knn(history: list[int], k: int = 4) -> int:
    if len(history) <= k:
        return history[-1]
    motif = history[-k:]
    best_next = history[-1]
    for index in range(len(history) - k - 1):
        if history[index : index + k] == motif:
            best_next = history[index + k]
    return best_next


def predict_orbit(history: list[int], max_cycle_len: int = 16) -> int:
    extraction = extract_orbit(history, max_cycle_len=max_cycle_len)
    cycle = [int(value) for value in extraction["cycle"]]
    if not cycle:
        return history[-1]
    last_offset = max(0, len(history) - int(extraction["tail_start"]) - 1)
    return cycle[(last_offset + 1) % len(cycle)]


def backtest_prices(
    symbol: str,
    prices: list[float],
    lookback: int = 18,
    max_cycle_len: int = 16,
    bucket_edges: list[float] | None = None,
) -> BacktestResponse:
    bucket_edges = bucket_edges or [-0.03, -0.01, -0.002, 0.002, 0.01, 0.03]
    states = bucketize_returns(pct_returns(prices), bucket_edges)
    predictions = {name: [] for name in ["last_state", "majority_window", "motif_knn", "orbit"]}
    actuals: list[int] = []
    for index in range(lookback, len(states)):
        history = states[:index]
        actuals.append(states[index])
        predictions["last_state"].append(predict_last_state(history))
        predictions["majority_window"].append(predict_majority_window(history, window=min(8, len(history))))
        predictions["motif_knn"].append(predict_motif_knn(history, k=4))
        predictions["orbit"].append(predict_orbit(history, max_cycle_len=max_cycle_len))

    details: dict[str, dict[str, float]] = {}
    scores: list[ModelScore] = []
    best_model = "last_state"
    best_accuracy = -1.0
    for model, values in predictions.items():
        correct = sum(1 for prediction, actual in zip(values, actuals) if prediction == actual)
        accuracy = correct / max(1, len(actuals))
        details[model] = {"accuracy": accuracy, "n": float(len(actuals))}
        scores.append(ModelScore(model=model, accuracy=accuracy, coverage=1.0))
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_model = model

    return BacktestResponse(
        symbol=symbol,
        n_predictions=len(actuals),
        scores=scores,
        best_model=best_model,
        details=details,
    )


def run_market_benchmark(dataset: dict[str, list[float]], lookback: int = 18) -> BenchmarkSummary:
    aggregate: dict[str, float] = {}
    counts: dict[str, int] = {}
    winners: list[str] = []
    for symbol, prices in dataset.items():
        result = backtest_prices(symbol, prices, lookback=lookback)
        winners.append(result.best_model)
        for score in result.scores:
            aggregate[score.model] = aggregate.get(score.model, 0.0) + score.accuracy
            counts[score.model] = counts.get(score.model, 0) + 1

    models: list[ModelScore] = []
    best_model = "last_state"
    best_accuracy = -1.0
    for model, total in aggregate.items():
        accuracy = total / counts[model]
        models.append(ModelScore(model=model, accuracy=round(accuracy, 4), coverage=1.0))
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_model = model

    models.sort(key=lambda item: item.accuracy, reverse=True)
    winner_share = winners.count(best_model) / len(winners) if winners else 0.0
    return BenchmarkSummary(
        dataset="demo_market_dataset",
        total_series=len(dataset),
        horizon=1,
        models=models,
        winner=best_model,
        winner_share=winner_share,
    )
