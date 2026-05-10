import pandas as pd

from app.schemas.trading import SignalResponse
from app.services.ai_engine import ai_decision_engine
from app.services.indicators import atr, bollinger_bands, ema, macd, rsi, vwap
from app.services.news import news_guard_service
from app.services.risk_engine import risk_engine
from app.services.smc import extract_smc_features


class StrategyEngine:
    def evaluate(self, symbol: str, market: str, timeframe: str, frame: pd.DataFrame) -> SignalResponse:
        close = frame["close"]
        ema_fast = ema(close, 9).iloc[-1]
        ema_slow = ema(close, 21).iloc[-1]
        rsi_value = float(rsi(close).fillna(50).iloc[-1])
        macd_line, macd_signal = macd(close)
        atr_value = float(atr(frame).bfill().iloc[-1])
        upper_band, lower_band = bollinger_bands(close)
        vwap_value = float(vwap(frame).iloc[-1])
        smc = extract_smc_features(frame)

        trend_score = min(1.0, max(0.0, 0.5 + (ema_fast - ema_slow) / max(close.iloc[-1], 1)))
        smc_bias = (
            0.15 * smc.bos
            + 0.10 * (not smc.choch)
            + 0.15 * smc.fair_value_gap
            + 0.15 * smc.discount_zone
            + 0.15 * smc.order_block_strength / 2.5
        )
        volatility_score = min(1.0, atr_value / max(close.iloc[-1] * 0.05, 0.01))

        ai_result = ai_decision_engine.evaluate(frame, trend_score, smc_bias, volatility_score)
        action = "hold"
        rr_ratio = 0.0
        reasons = [
            f"EMA9 {ema_fast:.2f} vs EMA21 {ema_slow:.2f}",
            f"RSI {rsi_value:.2f}",
            f"VWAP {vwap_value:.2f}",
        ]
        reasons.extend(ai_result.reasons)

        current_price = float(close.iloc[-1])
        if ema_fast > ema_slow and macd_line.iloc[-1] > macd_signal.iloc[-1] and current_price > vwap_value:
            action = "buy"
            stop = min(frame["low"].tail(5).min(), lower_band.iloc[-1])
            target = current_price + (current_price - stop) * 2.0
            rr_ratio = (target - current_price) / max(current_price - stop, 0.01)
        elif ema_fast < ema_slow and macd_line.iloc[-1] < macd_signal.iloc[-1] and current_price < vwap_value:
            action = "sell"
            stop = max(frame["high"].tail(5).max(), upper_band.iloc[-1])
            target = current_price - (stop - current_price) * 2.0
            rr_ratio = (current_price - target) / max(stop - current_price, 0.01)

        risk = risk_engine.assess(
            confidence=ai_result.confidence,
            rr_ratio=rr_ratio,
            volatility_score=volatility_score,
            daily_loss_percent=0.0,
            drawdown_percent=0.0,
            trade_count=0,
            equity=100000.0,
            entry=current_price,
            stop=current_price - atr_value if action == "buy" else current_price + atr_value,
        )
        reasons.extend(risk.reasons)
        news_ok, news_reasons = news_guard_service.can_trade(symbol)
        reasons.extend(news_reasons)

        if not risk.approved or not news_ok:
            action = "hold"

        return SignalResponse(
            symbol=symbol,
            market=market,
            timeframe=timeframe,
            action=action,
            confidence=round(ai_result.confidence, 4),
            rr_ratio=round(rr_ratio, 4),
            market_regime=ai_result.regime,
            reasons=reasons,
            risk_blocked=(not risk.approved) or (not news_ok),
        )


strategy_engine = StrategyEngine()
