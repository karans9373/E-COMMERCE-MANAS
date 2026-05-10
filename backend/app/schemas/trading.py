from pydantic import BaseModel


class ScanRequest(BaseModel):
    symbol: str
    market: str
    timeframe: str = "15m"
    limit: int = 250


class SignalResponse(BaseModel):
    symbol: str
    market: str
    timeframe: str
    action: str
    confidence: float
    rr_ratio: float
    market_regime: str
    reasons: list[str]
    risk_blocked: bool = False
