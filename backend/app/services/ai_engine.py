from dataclasses import dataclass

import pandas as pd


@dataclass
class AIResult:
    regime: str
    confidence: float
    fake_breakout_risk: float
    manipulation_risk: float
    reasons: list[str]


class AIDecisionEngine:
    def evaluate(self, frame: pd.DataFrame, trend_score: float, smc_bias: float, volatility_score: float) -> AIResult:
        regime = "trend" if trend_score > 0.58 else "range"
        fake_breakout_risk = max(0.0, min(1.0, 1 - trend_score + volatility_score * 0.25))
        manipulation_risk = max(0.0, min(1.0, 0.4 + volatility_score * 0.3 - smc_bias * 0.2))
        confidence = max(
            0.0,
            min(1.0, 0.45 * trend_score + 0.35 * smc_bias + 0.20 * (1 - fake_breakout_risk)),
        )
        reasons = [
            f"Regime classified as {regime}",
            f"Trend score {trend_score:.2f}",
            f"SMC bias {smc_bias:.2f}",
            f"Fake breakout risk {fake_breakout_risk:.2f}",
        ]
        return AIResult(
            regime=regime,
            confidence=confidence,
            fake_breakout_risk=fake_breakout_risk,
            manipulation_risk=manipulation_risk,
            reasons=reasons,
        )


ai_decision_engine = AIDecisionEngine()
