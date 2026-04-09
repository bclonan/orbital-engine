from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from orbit_contracts import (
    MarketBar,
    PaperOrderRequest,
    PaperOrderRecord,
    PaperPortfolio,
    PluginDescriptor,
    PluginHealth,
    PluginKind,
)


@dataclass(frozen=True)
class PluginContext:
    base_path: Path
    plugin_path: Path
    state_path: Path


class PluginBase:
    kind: PluginKind

    def __init__(self, descriptor: PluginDescriptor, context: PluginContext) -> None:
        self.descriptor = descriptor
        self.context = context

    def health(self) -> PluginHealth:
        raise NotImplementedError


class MarketDataPlugin(PluginBase):
    kind = PluginKind.MARKET_DATA

    def fetch_bars(self, symbols: list[str], timeframe: str, limit: int) -> dict[str, list[MarketBar]]:
        raise NotImplementedError


class ExecutionPlugin(PluginBase):
    kind = PluginKind.EXECUTION

    def portfolio(self, prices: dict[str, float] | None = None) -> PaperPortfolio:
        raise NotImplementedError

    def submit_order(self, request: PaperOrderRequest, price: float) -> PaperOrderRecord:
        raise NotImplementedError

    def reset(self) -> PaperPortfolio:
        raise NotImplementedError
