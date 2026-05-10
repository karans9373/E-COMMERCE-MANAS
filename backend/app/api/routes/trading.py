from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.models import Role, Trade, User
from app.db.session import get_db
from app.schemas.trading import ScanRequest
from app.services.execution_engine import execution_engine
from app.services.market_data import market_data_service
from app.services.paper_trading import paper_trading_service
from app.services.safety import safety_monitor
from app.services.strategy_engine import strategy_engine
from app.services.strategy_plugins.registry import strategy_plugin_registry

router = APIRouter()


class ManualTradeRequest(BaseModel):
    account_id: int
    symbol: str
    market: str
    timeframe: str = "15m"
    side: str
    quantity: float = Field(gt=0)
    entry_price: float = Field(gt=0)
    stop_loss: float = Field(gt=0)
    take_profit: float = Field(gt=0)


class PaperOrderRequest(BaseModel):
    symbol: str
    market: str
    timeframe: str = "15m"
    side: str
    quantity: float = Field(gt=0)
    entry_price: float = Field(gt=0)
    stop_loss: float = Field(gt=0)
    take_profit: float = Field(gt=0)


class PaperCloseRequest(BaseModel):
    exit_price: float = Field(gt=0)


class PaperWatchlistRequest(BaseModel):
    symbols: list[str]


@router.post("/scan")
async def scan_market(payload: ScanRequest, user: User = Depends(get_current_user)):
    candles = await market_data_service.get_candles(payload.symbol, payload.timeframe, payload.limit)
    signal = strategy_engine.evaluate(payload.symbol, payload.market, payload.timeframe, candles)
    return {"user": user.email, "signal": signal.model_dump()}


@router.post("/manual-order")
async def manual_order(
    payload: ManualTradeRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(Role.admin, Role.trader)),
):
    if safety_monitor.safe_mode:
        raise HTTPException(status_code=423, detail="Trading blocked by safe mode")

    result = await execution_engine.submit_manual_order(payload.model_dump())
    trade = Trade(**result["trade_record"])
    db.add(trade)
    db.commit()
    db.refresh(trade)
    return {"trade_id": trade.id, "status": result["status"]}


@router.post("/kill-switch")
async def kill_switch(_: User = Depends(require_role(Role.admin, Role.trader))):
    await safety_monitor.engage_kill_switch("Manual kill switch activated")
    return {"status": "safe_mode_enabled"}


@router.get("/strategies")
async def list_strategies(user: User = Depends(get_current_user)):
    return {"user": user.email, "strategies": strategy_plugin_registry.available()}


@router.get("/paper/dashboard")
async def get_paper_dashboard(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    account = paper_trading_service.ensure_account(db, user)
    trades = paper_trading_service.get_trades(db, account.id)
    updated = False
    for trade in trades:
        if trade.status == "closed":
            continue
        candles = await market_data_service.get_candles(trade.symbol, trade.timeframe or "15m", 2)
        last_price = float(candles["close"].iloc[-1])
        paper_trading_service.set_price_marker(trade, last_price)
        updated = True

    if updated:
        db.commit()
        for trade in trades:
            db.refresh(trade)

    return {
        "account": paper_trading_service.account_snapshot(trades),
        "positions": [paper_trading_service.serialize_trade(trade) for trade in trades if trade.status != "closed"],
        "history": [paper_trading_service.serialize_trade(trade) for trade in trades[:20]],
        "watchlist": list(paper_trading_service.state.watchlist),
        "safe_mode": safety_monitor.safe_mode,
    }


@router.post("/paper/order")
async def place_paper_order(
    payload: PaperOrderRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(Role.admin, Role.trader)),
):
    if safety_monitor.safe_mode:
        raise HTTPException(status_code=423, detail="Safe mode is active. Disable or reset protection first.")

    account = paper_trading_service.ensure_account(db, user)
    result = await execution_engine.submit_manual_order(
        {
            **payload.model_dump(),
            "account_id": account.id,
            "side": payload.side.lower(),
        }
    )
    trade = Trade(**result["trade_record"])
    paper_trading_service.set_price_marker(trade, payload.entry_price)
    db.add(trade)
    db.commit()
    db.refresh(trade)
    return {"status": result["status"], "trade": paper_trading_service.serialize_trade(trade)}


@router.post("/paper/close/{trade_id}")
async def close_paper_trade(
    trade_id: int,
    payload: PaperCloseRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(Role.admin, Role.trader)),
):
    account = paper_trading_service.ensure_account(db, user)
    trade = db.query(Trade).filter(Trade.id == trade_id, Trade.account_id == account.id).first()
    if not trade:
        raise HTTPException(status_code=404, detail="Trade not found")
    if trade.status == "closed":
        raise HTTPException(status_code=400, detail="Trade already closed")

    paper_trading_service.close_trade(trade, payload.exit_price)
    execution_engine.release_symbol_lock(account.id, trade.symbol, trade.side.value)
    db.add(trade)
    db.commit()
    db.refresh(trade)
    return {"status": "closed", "trade": paper_trading_service.serialize_trade(trade)}


@router.post("/paper/bot/{action}")
async def control_paper_bot(
    action: str,
    _: User = Depends(require_role(Role.admin, Role.trader)),
):
    if action not in {"start", "pause"}:
        raise HTTPException(status_code=400, detail="Unsupported bot action")
    return paper_trading_service.update_bot_state(action)


@router.get("/paper/scanner")
async def get_paper_scanner(user: User = Depends(get_current_user)):
    scans: list[dict] = []
    for symbol in paper_trading_service.state.watchlist:
        market = "forex" if "USD" in symbol or "XAU" in symbol else "equity"
        candles = await market_data_service.get_candles(symbol, "15m", 180)
        signal = strategy_engine.evaluate(symbol, market, "15m", candles)
        scans.append(signal.model_dump())
    return {"user": user.email, "signals": scans}


@router.get("/paper/chart")
async def get_paper_chart(
    symbol: str,
    timeframe: str = "15m",
    limit: int = 120,
    user: User = Depends(get_current_user),
):
    market = "crypto" if "BTC" in symbol.upper() else "forex" if "USD" in symbol.upper() or "XAU" in symbol.upper() else "equity"
    candles = await market_data_service.get_candles(symbol, timeframe, limit)
    signal = strategy_engine.evaluate(symbol, market, timeframe, candles)
    payload = []
    for index, row in candles.reset_index(drop=True).iterrows():
        payload.append(
            {
                "time": index + 1,
                "open": round(float(row["open"]), 4),
                "high": round(float(row["high"]), 4),
                "low": round(float(row["low"]), 4),
                "close": round(float(row["close"]), 4),
                "volume": round(float(row["volume"]), 2),
            }
        )
    return {
        "symbol": symbol.upper(),
        "timeframe": timeframe,
        "signal": signal.model_dump(),
        "candles": payload,
        "last_price": payload[-1]["close"] if payload else None,
    }


@router.post("/paper/watchlist")
async def update_paper_watchlist(
    payload: PaperWatchlistRequest,
    _: User = Depends(require_role(Role.admin, Role.trader)),
):
    return paper_trading_service.update_watchlist(payload.symbols)
