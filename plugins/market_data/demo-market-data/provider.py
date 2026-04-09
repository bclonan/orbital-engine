from __future__ import annotations

import csv
from datetime import UTC, datetime, timedelta
from pathlib import Path

from orbit_contracts import MarketBar, PluginHealth
from orbit_api.plugins.base import MarketDataPlugin


class DemoMarketDataPlugin(MarketDataPlugin):
    def health(self) -> PluginHealth:
        return PluginHealth(
            plugin_id=self.descriptor.id,
            kind=self.descriptor.kind,
            status="healthy",
            configured=True,
            detail="Local deterministic market data available.",
            last_checked=datetime.now(UTC).isoformat(),
        )

    def fetch_bars(self, symbols: list[str], timeframe: str, limit: int) -> dict[str, list[MarketBar]]:
        rows = self._load_rows()
        selected = {}
        for symbol in symbols:
            prices = rows.get(symbol.upper(), [])[-limit:]
            bars: list[MarketBar] = []
            for index, price in enumerate(prices):
                timestamp = datetime.now(UTC) - timedelta(hours=len(prices) - index)
                bars.append(
                    MarketBar(
                        timestamp=timestamp.isoformat(),
                        symbol=symbol.upper(),
                        open=price,
                        high=price,
                        low=price,
                        close=price,
                        volume=1000 + index * 20,
                    )
                )
            selected[symbol.upper()] = bars
        return selected

    def _load_rows(self) -> dict[str, list[float]]:
        prices_path = Path(self.context.base_path) / "data" / "demo" / "market_prices.csv"
        grouped: dict[str, list[float]] = {}
        with prices_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                grouped.setdefault(row["symbol"].upper(), []).append(float(row["price"]))
        return grouped
