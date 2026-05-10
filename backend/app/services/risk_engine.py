from dataclasses import dataclass

from app.core.config import get_settings

settings = get_settings()


@dataclass
class RiskAssessment:
    approved: bool
    reasons: list[str]
    position_size: float
    risk_percent: float


class RiskEngine:
    def __init__(self) -> None:
        self.loss_streak = 0

    def position_size(self, equity: float, risk_percent: float, entry: float, stop: float) -> float:
        risk_amount = equity * (risk_percent / 100)
        risk_per_unit = abs(entry - stop)
        if risk_per_unit <= 0:
            return 0.0
        return round(risk_amount / risk_per_unit, 4)

    def assess(
        self,
        confidence: float,
        rr_ratio: float,
        volatility_score: float,
        daily_loss_percent: float,
        drawdown_percent: float,
        trade_count: int,
        equity: float,
        entry: float,
        stop: float,
    ) -> RiskAssessment:
        reasons: list[str] = []
        approved = True
        risk_percent = settings.default_risk_per_trade

        if confidence < 0.62:
            approved = False
            reasons.append("Confidence below threshold")
        if rr_ratio < 1.8:
            approved = False
            reasons.append("Risk reward too weak")
        if volatility_score > 0.75:
            approved = False
            reasons.append("Volatility too elevated")
        if daily_loss_percent >= settings.max_daily_loss_percent:
            approved = False
            reasons.append("Daily loss limit reached")
        if drawdown_percent >= settings.max_drawdown_percent:
            approved = False
            reasons.append("Max drawdown breached")
        if trade_count >= settings.max_trades_per_day:
            approved = False
            reasons.append("Max trades for session reached")

        if self.loss_streak >= 2:
            risk_percent *= 0.5
            reasons.append("Risk auto-reduced after recent losses")

        size = self.position_size(equity, risk_percent, entry, stop)
        if size <= 0:
            approved = False
            reasons.append("Invalid position size")

        return RiskAssessment(approved=approved, reasons=reasons, position_size=size, risk_percent=risk_percent)


risk_engine = RiskEngine()
