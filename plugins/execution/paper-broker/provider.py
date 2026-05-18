from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from orbit_contracts import PaperOrderRecord, PaperOrderRequest, PaperOrderSide, PaperPortfolio, PaperPosition, PluginHealth
from orbit_api.plugins.base import ExecutionPlugin


DEFAULT_STATE = {
    "cash": 100000.0,
    "realized_pnl": 0.0,
    "orders": [],
    "positions": {},
}


def _atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(f"{path.suffix}.tmp")
    temp_path.write_text(content, encoding="utf-8")
    temp_path.replace(path)


class PaperBrokerPlugin(ExecutionPlugin):
    def __init__(self, descriptor, context) -> None:
        super().__init__(descriptor, context)
        self.context.state_path.mkdir(parents=True, exist_ok=True)
        self.state_file = Path(self.context.state_path) / "state.json"
        if not self.state_file.exists():
            self._write_state(deepcopy(DEFAULT_STATE))

    def health(self) -> PluginHealth:
        return PluginHealth(
            plugin_id=self.descriptor.id,
            kind=self.descriptor.kind,
            status="healthy",
            configured=True,
            detail="Local paper broker ready with durable state.",
            last_checked=datetime.now(UTC).isoformat(),
        )

    def portfolio(self, prices: dict[str, float] | None = None) -> PaperPortfolio:
        state = self._read_state()
        positions: list[PaperPosition] = []
        equity = state["cash"]
        for symbol, raw in state["positions"].items():
            market_price = float((prices or {}).get(symbol, raw["avg_price"]))
            quantity = float(raw["quantity"])
            cost_basis = quantity * float(raw["avg_price"])
            market_value = quantity * market_price
            unrealized_pnl = market_value - cost_basis
            positions.append(
                PaperPosition(
                    symbol=symbol,
                    quantity=quantity,
                    avg_price=float(raw["avg_price"]),
                    market_price=market_price,
                    market_value=market_value,
                    cost_basis=cost_basis,
                    unrealized_pnl=unrealized_pnl,
                    unrealized_pnl_pct=(unrealized_pnl / cost_basis) if cost_basis else 0.0,
                )
            )
            equity += market_value

        orders = [PaperOrderRecord.model_validate(item) for item in state["orders"]]
        orders.sort(key=lambda item: item.submitted_at, reverse=True)
        return PaperPortfolio(
            plugin_id=self.descriptor.id,
            cash=float(state["cash"]),
            equity=equity,
            buying_power=float(state["cash"]),
            realized_pnl=float(state["realized_pnl"]),
            positions=sorted(positions, key=lambda item: item.symbol),
            orders=orders[:25],
            updated_at=datetime.now(UTC).isoformat(),
            notes=["Local paper broker; no live order routing.", "Use with a market-data plugin for mark-to-market updates."],
        )

    def submit_order(self, request: PaperOrderRequest, price: float) -> PaperOrderRecord:
        state = self._read_state()
        symbol = request.symbol.upper()
        quantity = float(request.quantity)
        price = float(price)
        notional = quantity * price
        positions = state["positions"]
        current = positions.get(symbol, {"quantity": 0.0, "avg_price": 0.0})

        status = "filled"
        if request.side == PaperOrderSide.BUY:
            if state["cash"] < notional:
                status = "rejected"
            else:
                new_qty = float(current["quantity"]) + quantity
                new_cost = (float(current["quantity"]) * float(current["avg_price"])) + notional
                positions[symbol] = {"quantity": new_qty, "avg_price": (new_cost / new_qty) if new_qty else 0.0}
                state["cash"] -= notional
        else:
            if float(current["quantity"]) < quantity:
                status = "rejected"
            else:
                remaining = float(current["quantity"]) - quantity
                avg_price = float(current["avg_price"])
                state["cash"] += notional
                state["realized_pnl"] += (price - avg_price) * quantity
                if remaining <= 0:
                    positions.pop(symbol, None)
                else:
                    positions[symbol] = {"quantity": remaining, "avg_price": avg_price}

        record = PaperOrderRecord(
            id=f"order-{uuid4().hex[:10]}",
            plugin_id=self.descriptor.id,
            market_plugin_id=request.market_plugin_id,
            symbol=symbol,
            side=request.side,
            quantity=quantity,
            price=price,
            notional=notional,
            status=status,
            submitted_at=datetime.now(UTC).isoformat(),
            notes=request.notes,
        )
        state["orders"].append(record.model_dump(mode="json"))
        self._write_state(state)
        return record

    def reset(self) -> PaperPortfolio:
        self._write_state(deepcopy(DEFAULT_STATE))
        return self.portfolio()

    def _read_state(self) -> dict:
        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def _write_state(self, payload: dict) -> None:
        _atomic_write_text(self.state_file, json.dumps(payload, indent=2))
