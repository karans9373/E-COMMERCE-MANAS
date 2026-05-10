from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Trade, User
from app.db.session import get_db
from app.services.portfolio import portfolio_service

router = APIRouter()


@router.get("/dashboard")
def get_dashboard(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    total_trades = db.scalar(select(func.count()).select_from(Trade)) or 0
    pnl = db.scalar(select(func.coalesce(func.sum(Trade.realized_pnl), 0.0))) or 0.0
    open_trades = db.scalar(select(func.count()).select_from(Trade).where(Trade.status == "open")) or 0
    return {
        "summary": {
            "total_trades": total_trades,
            "realized_pnl": pnl,
            "open_trades": open_trades,
            "risk_exposure": portfolio_service.current_exposure(),
        },
        "equity_curve": portfolio_service.mock_equity_curve(),
    }


@router.get("/demo-dashboard")
def get_demo_dashboard():
    return {
        "summary": {
            "total_trades": 48,
            "realized_pnl": 124800.0,
            "open_trades": 3,
            "risk_exposure": 1.8,
        },
        "equity_curve": portfolio_service.mock_equity_curve(),
        "trades": [
            {"symbol": "NSE:RELIANCE", "side": "BUY", "status": "MANAGED", "confidence": 0.81, "pnl": "+Rs 12,420"},
            {"symbol": "XAUUSD", "side": "SELL", "status": "OPEN", "confidence": 0.74, "pnl": "+Rs 4,280"},
            {"symbol": "USDINR", "side": "BUY", "status": "CLOSED", "confidence": 0.69, "pnl": "-Rs 1,120"},
            {"symbol": "NSE:BANKNIFTY", "side": "SELL", "status": "OPEN", "confidence": 0.84, "pnl": "+Rs 9,760"},
        ],
    }
