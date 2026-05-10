from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.db.models import BrokerAccount, OrderSide, Trade, User


@dataclass
class PaperBotState:
    running: bool = False
    mode: str = "paper"
    risk_per_trade: float = 0.5
    max_trades_per_day: int = 5
    watchlist: tuple[str, ...] = ("XAUUSD", "BTCUSD", "NSE:RELIANCE", "NSE:BANKNIFTY")


class PaperTradingService:
    def __init__(self) -> None:
        self.initial_balance = 100000.0
        self.state = PaperBotState()

    def ensure_account(self, db: Session, user: User) -> BrokerAccount:
        account = (
            db.query(BrokerAccount)
            .filter(BrokerAccount.user_id == user.id, BrokerAccount.broker_name == "paper", BrokerAccount.label == "Paper Trading")
            .first()
        )
        if account:
            return account

        account = BrokerAccount(
            user_id=user.id,
            broker_name="paper",
            label="Paper Trading",
            encrypted_credentials={},
            is_active=True,
        )
        db.add(account)
        db.commit()
        db.refresh(account)
        return account

    def get_trades(self, db: Session, account_id: int) -> list[Trade]:
        return db.query(Trade).filter(Trade.account_id == account_id).order_by(Trade.opened_at.desc()).all()

    def serialize_trade(self, trade: Trade) -> dict:
        last_price = trade.metadata_json.get("last_price", trade.entry_price)
        current_pnl = trade.realized_pnl if trade.status == "closed" else self._calculate_pnl(trade.side, trade.entry_price, last_price, trade.quantity)
        return {
            "id": trade.id,
            "symbol": trade.symbol,
            "market": trade.market,
            "side": trade.side.value.upper(),
            "status": trade.status.upper(),
            "quantity": trade.quantity,
            "entry_price": trade.entry_price,
            "stop_loss": trade.stop_loss,
            "take_profit": trade.take_profit,
            "confidence": trade.ai_confidence,
            "pnl": round(current_pnl, 2),
            "opened_at": trade.opened_at.isoformat(),
        }

    def account_snapshot(self, trades: list[Trade]) -> dict:
        realized = sum(trade.realized_pnl for trade in trades)
        unrealized = 0.0
        open_count = 0
        for trade in trades:
            if trade.status != "closed":
                open_count += 1
                last_price = trade.metadata_json.get("last_price", trade.entry_price)
                unrealized += self._calculate_pnl(trade.side, trade.entry_price, last_price, trade.quantity)

        balance = self.initial_balance + realized
        equity = balance + unrealized
        return {
            "balance": round(balance, 2),
            "equity": round(equity, 2),
            "realized_pnl": round(realized, 2),
            "unrealized_pnl": round(unrealized, 2),
            "open_positions": open_count,
            "total_trades": len(trades),
            "bot_running": self.state.running,
            "mode": self.state.mode,
            "risk_per_trade": self.state.risk_per_trade,
            "max_trades_per_day": self.state.max_trades_per_day,
        }

    def close_trade(self, trade: Trade, exit_price: float) -> Trade:
        pnl = self._calculate_pnl(trade.side, trade.entry_price, exit_price, trade.quantity)
        trade.realized_pnl = round(pnl, 2)
        trade.status = "closed"
        trade.closed_at = datetime.now(UTC).replace(tzinfo=None)
        trade.metadata_json = {**trade.metadata_json, "last_price": exit_price, "exit_price": exit_price}
        return trade

    def update_bot_state(self, action: str) -> dict:
        if action == "start":
            self.state.running = True
        elif action == "pause":
            self.state.running = False
        return {
            "running": self.state.running,
            "mode": self.state.mode,
            "watchlist": list(self.state.watchlist),
        }

    def set_price_marker(self, trade: Trade, last_price: float) -> Trade:
        trade.metadata_json = {**trade.metadata_json, "last_price": last_price}
        return trade

    def update_watchlist(self, symbols: list[str]) -> dict:
        cleaned = tuple(dict.fromkeys(symbol.strip().upper() for symbol in symbols if symbol.strip()))
        if cleaned:
            self.state.watchlist = cleaned
        return {"watchlist": list(self.state.watchlist)}

    def _calculate_pnl(self, side: OrderSide, entry: float, exit_price: float, quantity: float) -> float:
        move = exit_price - entry
        directional_move = move if side == OrderSide.buy else -move
        return directional_move * quantity


paper_trading_service = PaperTradingService()
