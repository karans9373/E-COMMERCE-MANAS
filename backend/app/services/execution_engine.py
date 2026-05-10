from datetime import datetime

from app.core.logging import logger
from app.db.models import OrderSide
from app.services.brokers.registry import broker_registry
from app.services.safety import safety_monitor


class ExecutionEngine:
    def __init__(self) -> None:
        self._active_symbols: set[str] = set()

    async def submit_manual_order(self, payload: dict) -> dict:
        symbol_key = f"{payload['account_id']}:{payload['symbol']}:{payload['side']}"
        if symbol_key in self._active_symbols:
            raise ValueError("Duplicate trade prevented")

        if safety_monitor.safe_mode:
            raise RuntimeError("Trading disabled in safe mode")

        self._active_symbols.add(symbol_key)
        broker = broker_registry.get("paper")
        order_result = await broker.place_order(payload)
        logger.info(f"Order submitted for {payload['symbol']}: {order_result['status']}")
        return {
            "status": order_result["status"],
            "trade_record": {
                "account_id": payload["account_id"],
                "symbol": payload["symbol"],
                "market": payload["market"],
                "timeframe": payload["timeframe"],
                "side": OrderSide(payload["side"]),
                "quantity": payload["quantity"],
                "entry_price": payload["entry_price"],
                "stop_loss": payload["stop_loss"],
                "take_profit": payload["take_profit"],
                "status": "open",
                "ai_confidence": payload.get("ai_confidence", 0.5),
                "rr_ratio": payload.get("rr_ratio", 2.0),
                "realized_pnl": 0.0,
                "metadata_json": {"broker_order_id": order_result["broker_order_id"]},
                "opened_at": datetime.utcnow(),
            },
        }

    def release_symbol_lock(self, account_id: int, symbol: str, side: str) -> None:
        symbol_key = f"{account_id}:{symbol}:{side}"
        self._active_symbols.discard(symbol_key)


execution_engine = ExecutionEngine()
