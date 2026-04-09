from __future__ import annotations

from datetime import UTC, datetime

import httpx

from orbit_contracts import MarketBar, PluginHealth
from orbit_api.plugins.base import MarketDataPlugin


TIMEFRAME_TO_GRANULARITY = {
    "15m": 900,
    "1h": 3600,
    "6h": 21600,
    "1d": 86400,
}


class CoinbasePublicPlugin(MarketDataPlugin):
    def health(self) -> PluginHealth:
        try:
            with httpx.Client(timeout=10.0, headers={"User-Agent": "orbit-ai-engine"}) as client:
                response = client.get("https://api.exchange.coinbase.com/products/BTC-USD/ticker")
                response.raise_for_status()
            status = "healthy"
            detail = "Public crypto market data reachable."
            configured = True
        except Exception as exc:  # noqa: BLE001
            status = "degraded"
            detail = f"Connectivity issue: {exc}"
            configured = False
        return PluginHealth(
            plugin_id=self.descriptor.id,
            kind=self.descriptor.kind,
            status=status,
            configured=configured,
            detail=detail,
            last_checked=datetime.now(UTC).isoformat(),
        )

    def fetch_bars(self, symbols: list[str], timeframe: str, limit: int) -> dict[str, list[MarketBar]]:
        granularity = TIMEFRAME_TO_GRANULARITY.get(timeframe, 3600)
        bars: dict[str, list[MarketBar]] = {}
        with httpx.Client(timeout=15.0, headers={"User-Agent": "orbit-ai-engine"}) as client:
            for symbol in symbols:
                normalized = symbol.upper()
                response = client.get(
                    f"https://api.exchange.coinbase.com/products/{normalized}/candles",
                    params={"granularity": granularity},
                )
                response.raise_for_status()
                payload = response.json()[:limit]
                series: list[MarketBar] = []
                for timestamp, low, high, open_, close, volume in reversed(payload):
                    series.append(
                        MarketBar(
                            timestamp=datetime.fromtimestamp(timestamp, tz=UTC).isoformat(),
                            symbol=normalized,
                            open=float(open_),
                            high=float(high),
                            low=float(low),
                            close=float(close),
                            volume=float(volume),
                        )
                    )
                bars[normalized] = series
        return bars
