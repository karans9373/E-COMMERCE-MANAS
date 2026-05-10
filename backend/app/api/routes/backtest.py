from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import BacktestRun, User
from app.db.session import get_db
from app.services.backtest import backtest_service

router = APIRouter()


class BacktestRequest(BaseModel):
    symbol: str
    market: str
    timeframe: str
    bars: int = 500
    strategy_name: str = "smc_confluence"
    source: str = "auto"
    starting_equity: float = 100000.0
    risk_percent: float = 0.5
    max_hold_bars: int = 24
    slippage_bps: float = 2.0


@router.post("/run")
async def run_backtest(
    payload: BacktestRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await backtest_service.run(
        payload.symbol,
        payload.market,
        payload.timeframe,
        payload.bars,
        source=payload.source,
        starting_equity=payload.starting_equity,
        risk_percent=payload.risk_percent,
        max_hold_bars=payload.max_hold_bars,
        slippage_bps=payload.slippage_bps,
    )
    backtest = BacktestRun(
        strategy_name=payload.strategy_name,
        symbol=payload.symbol,
        market=payload.market,
        timeframe=payload.timeframe,
        parameters=result["parameters"],
        metrics=result["metrics"],
        equity_curve=result["equity_curve"],
    )
    db.add(backtest)
    db.commit()
    db.refresh(backtest)
    return {"id": backtest.id, "metrics": result["metrics"], "trade_log": result["trade_log"], "parameters": result["parameters"]}
