from __future__ import annotations

from orbit_contracts import OrbitExtractionResponse, OrbitizedMarketResponse

from .extractor import extract_orbit

RETURN_BANDS = {
    0: "large_down",
    1: "down",
    2: "soft_down",
    3: "flat",
    4: "soft_up",
    5: "up",
    6: "large_up",
}


def pct_returns(prices: list[float]) -> list[float]:
    returns: list[float] = []
    for index in range(1, len(prices)):
        previous = prices[index - 1]
        current = prices[index]
        returns.append(0.0 if previous == 0 else (current - previous) / previous)
    return returns


def bucketize_returns(returns: list[float], edges: list[float]) -> list[int]:
    states: list[int] = []
    for value in returns:
        bucket = 0
        while bucket < len(edges) and value > edges[bucket]:
            bucket += 1
        states.append(bucket)
    return states


def regime_label(cycle: list[int]) -> str:
    unique_states = len(set(cycle))
    if unique_states == 1:
        return "sink_or_stable_band"
    if len(cycle) <= 3:
        return "micro_regime"
    if len(cycle) <= 8:
        return "structured_orbit"
    return "long_cycle_or_unstable"


def forecast_next_state_from_states(states: list[int], max_cycle_len: int = 16) -> dict[str, object]:
    extraction = extract_orbit(states, max_cycle_len=max_cycle_len)
    cycle = [int(value) for value in extraction["cycle"]]
    if cycle:
        last_offset = max(0, len(states) - int(extraction["tail_start"]) - 1)
        next_state = cycle[(last_offset + 1) % len(cycle)]
    else:
        next_state = states[-1]
    return {
        "extraction": OrbitExtractionResponse.model_validate(extraction),
        "next_state_forecast": next_state,
        "next_return_band": RETURN_BANDS.get(int(next_state), "unknown"),
        "regime_label": regime_label(cycle) if cycle else "unknown",
    }


def orbitize_prices(
    symbol: str,
    prices: list[float],
    max_cycle_len: int = 16,
    bucket_edges: list[float] | None = None,
) -> OrbitizedMarketResponse:
    bucket_edges = bucket_edges or [-0.03, -0.01, -0.002, 0.002, 0.01, 0.03]
    states = bucketize_returns(pct_returns(prices), bucket_edges)
    forecast = forecast_next_state_from_states(states, max_cycle_len=max_cycle_len)
    return OrbitizedMarketResponse(
        symbol=symbol,
        states=states,
        extraction=forecast["extraction"],
        next_state_forecast=int(forecast["next_state_forecast"]),
        next_return_band=str(forecast["next_return_band"]),
        regime_label=str(forecast["regime_label"]),
    )
