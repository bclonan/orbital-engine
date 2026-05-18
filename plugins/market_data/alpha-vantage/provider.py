from __future__ import annotations

import os
from datetime import UTC, datetime

import httpx

from orbit_contracts import MarketBar, PluginHealth
from orbit_api.plugins.base import MarketDataPlugin


class AlphaVantagePlugin(MarketDataPlugin):
    def __init__(self, descriptor, context) -> None:
        super().__init__(descriptor, context)
        self.api_key = os.getenv("ALPHAVANTAGE_API_KEY", "").strip()

    def health(self) -> PluginHealth:
        configured = bool(self.api_key)
        detail = "API key detected." if configured else "Missing ALPHAVANTAGE_API_KEY."
        return PluginHealth(
            plugin_id=self.descriptor.id,
            kind=self.descriptor.kind,
            status="healthy" if configured else "degraded",
            configured=configured,
            detail=detail,
            last_checked=datetime.now(UTC).isoformat(),
        )

    def fetch_bars(self, symbols: list[str], timeframe: str, limit: int) -> dict[str, list[MarketBar]]:
        if not self.api_key:
            raise ValueError("Alpha Vantage plugin requires ALPHAVANTAGE_API_KEY.")
        bars: dict[str, list[MarketBar]] = {}
        with httpx.Client(timeout=20.0) as client:
            for symbol in symbols:
                normalized = symbol.upper()
                params = self._params_for(symbol=normalized, timeframe=timeframe)
                response = client.get("https://www.alphavantage.co/query", params=params)
                response.raise_for_status()
                payload = response.json()
                series_key = next((key for key in payload if "Time Series" in key), "")
                if not series_key:
                    raise ValueError(payload.get("Note") or payload.get("Error Message") or f"No time series returned for {normalized}.")
                rows = payload[series_key]
                values: list[MarketBar] = []
                for timestamp, item in list(rows.items())[:limit]:
                    values.append(
                        MarketBar(
                            timestamp=datetime.fromisoformat(timestamp).replace(tzinfo=UTC).isoformat(),
                            symbol=normalized,
                            open=float(item["1. open"]),
                            high=float(item["2. high"]),
                            low=float(item["3. low"]),
                            close=float(item["4. close"]),
                            volume=float(item.get("5. volume", 0.0)),
                        )
                    )
                bars[normalized] = list(reversed(values))
        return bars

    def _params_for(self, symbol: str, timeframe: str) -> dict[str, str]:
        if timeframe == "1d":
            return {
                "function": "TIME_SERIES_DAILY",
                "symbol": symbol,
                "outputsize": "compact",
                "apikey": self.api_key,
            }
        interval = "60min" if timeframe == "1h" else "15min"
        return {
            "function": "TIME_SERIES_INTRADAY",
            "symbol": symbol,
            "interval": interval,
            "outputsize": "compact",
            "apikey": self.api_key,
        }
