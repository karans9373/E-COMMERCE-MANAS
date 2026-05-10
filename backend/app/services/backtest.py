import math
import random
from statistics import mean, pstdev

import pandas as pd

from app.services.historical_data import historical_data_service
from app.services.indicators import atr
from app.services.risk_engine import risk_engine
from app.services.strategy_engine import strategy_engine


class BacktestService:
    async def run(
        self,
        symbol: str,
        market: str,
        timeframe: str,
        bars: int,
        source: str = "auto",
        starting_equity: float = 100000.0,
        risk_percent: float = 0.5,
        max_hold_bars: int = 24,
        slippage_bps: float = 2.0,
    ) -> dict:
        candles, data_meta = await historical_data_service.load(symbol, timeframe, bars, source)
        if len(candles) < 80:
            raise ValueError("Not enough historical bars for backtest")

        equity = starting_equity
        equity_curve: list[dict[str, float | int]] = []
        trade_log: list[dict] = []
        returns: list[float] = []
        warmup = 50
        idx = warmup

        while idx < len(candles) - 2:
            sample = candles.iloc[: idx + 1].copy()
            signal = strategy_engine.evaluate(symbol, market, timeframe, sample)
            equity_curve.append({"step": idx + 1, "equity": round(equity, 2)})

            if signal.action == "hold" or signal.risk_blocked:
                idx += 1
                continue

            direction = signal.action
            entry_bar = candles.iloc[idx + 1]
            atr_value = float(atr(sample).bfill().iloc[-1])
            if math.isnan(atr_value) or atr_value <= 0:
                idx += 1
                continue

            entry_price = self._entry_price(float(entry_bar["open"]), direction, slippage_bps)
            stop_distance = max(atr_value * 1.25, entry_price * (0.003 if market != "crypto" else 0.008))
            stop_loss, take_profit = self._protective_levels(direction, entry_price, stop_distance)
            quantity = risk_engine.position_size(equity, risk_percent, entry_price, stop_loss)
            if quantity <= 0:
                idx += 1
                continue

            exit_idx, exit_price, exit_reason = self._find_exit(
                candles,
                symbol,
                market,
                timeframe,
                direction,
                idx + 1,
                stop_loss,
                take_profit,
                max_hold_bars,
            )
            pnl = self._pnl(direction, entry_price, exit_price, quantity)
            previous_equity = equity
            equity += pnl
            returns.append(pnl / previous_equity if previous_equity else 0.0)
            trade_log.append(
                {
                    "symbol": symbol,
                    "side": direction.upper(),
                    "entry_index": idx + 1,
                    "exit_index": exit_idx,
                    "entry_price": round(entry_price, 4),
                    "exit_price": round(exit_price, 4),
                    "stop_loss": round(stop_loss, 4),
                    "take_profit": round(take_profit, 4),
                    "quantity": round(quantity, 4),
                    "pnl": round(pnl, 2),
                    "exit_reason": exit_reason,
                    "confidence": signal.confidence,
                    "rr_ratio": signal.rr_ratio,
                }
            )
            equity_curve.append({"step": exit_idx + 1, "equity": round(equity, 2)})
            idx = exit_idx + 1

        metrics = self._metrics(starting_equity, equity, equity_curve, trade_log, returns)
        return {
            "parameters": {
                "bars": bars,
                "source": data_meta["source"],
                "risk_percent": risk_percent,
                "max_hold_bars": max_hold_bars,
                "slippage_bps": slippage_bps,
            },
            "equity_curve": equity_curve,
            "metrics": metrics,
            "trade_log": trade_log,
        }

    def _find_exit(
        self,
        candles: pd.DataFrame,
        symbol: str,
        market: str,
        timeframe: str,
        direction: str,
        entry_idx: int,
        stop_loss: float,
        take_profit: float,
        max_hold_bars: int,
    ) -> tuple[int, float, str]:
        max_idx = min(len(candles) - 1, entry_idx + max_hold_bars)
        for idx in range(entry_idx + 1, max_idx + 1):
            bar = candles.iloc[idx]
            bar_low = float(bar["low"])
            bar_high = float(bar["high"])
            if direction == "buy":
                if bar_low <= stop_loss:
                    return idx, stop_loss, "stop_loss"
                if bar_high >= take_profit:
                    return idx, take_profit, "take_profit"
            else:
                if bar_high >= stop_loss:
                    return idx, stop_loss, "stop_loss"
                if bar_low <= take_profit:
                    return idx, take_profit, "take_profit"

            sample = candles.iloc[: idx + 1].copy()
            signal = strategy_engine.evaluate(symbol, market, timeframe, sample)
            if (direction == "buy" and signal.action == "sell") or (direction == "sell" and signal.action == "buy"):
                return idx, float(bar["close"]), "signal_flip"

        final_bar = candles.iloc[max_idx]
        return max_idx, float(final_bar["close"]), "time_exit"

    def _entry_price(self, open_price: float, direction: str, slippage_bps: float) -> float:
        slippage = open_price * (slippage_bps / 10000)
        return open_price + slippage if direction == "buy" else open_price - slippage

    def _protective_levels(self, direction: str, entry_price: float, stop_distance: float) -> tuple[float, float]:
        if direction == "buy":
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + stop_distance * 2.0
        else:
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - stop_distance * 2.0
        return stop_loss, take_profit

    def _pnl(self, direction: str, entry_price: float, exit_price: float, quantity: float) -> float:
        move = exit_price - entry_price
        return move * quantity if direction == "buy" else -move * quantity

    def _metrics(
        self,
        starting_equity: float,
        ending_equity: float,
        equity_curve: list[dict[str, float | int]],
        trade_log: list[dict],
        returns: list[float],
    ) -> dict:
        pnl_values = [trade["pnl"] for trade in trade_log]
        gross_profit = sum(value for value in pnl_values if value > 0)
        gross_loss = abs(sum(value for value in pnl_values if value < 0))
        win_count = sum(1 for value in pnl_values if value > 0)
        loss_count = sum(1 for value in pnl_values if value <= 0)
        win_rate = round((win_count / len(trade_log)) * 100, 2) if trade_log else 0.0
        profit_factor = round(gross_profit / gross_loss, 4) if gross_loss else 0.0
        expectancy = round(mean(pnl_values), 2) if pnl_values else 0.0
        max_drawdown = self._max_drawdown(equity_curve)
        sharpe = self._sharpe(returns)
        monte_carlo = self._monte_carlo(pnl_values, starting_equity)
        return {
            "starting_equity": round(starting_equity, 2),
            "ending_equity": round(ending_equity, 2),
            "net_profit": round(ending_equity - starting_equity, 2),
            "trades": len(trade_log),
            "wins": win_count,
            "losses": loss_count,
            "win_rate": win_rate,
            "profit_factor": profit_factor,
            "expectancy": expectancy,
            "max_drawdown_percent": max_drawdown,
            "sharpe_estimate": sharpe,
            "monte_carlo_min": monte_carlo["min"],
            "monte_carlo_median": monte_carlo["median"],
            "monte_carlo_max": monte_carlo["max"],
        }

    def _max_drawdown(self, equity_curve: list[dict[str, float | int]]) -> float:
        peak = 0.0
        max_drawdown = 0.0
        for point in equity_curve:
            equity = float(point["equity"])
            peak = max(peak, equity)
            if peak:
                max_drawdown = max(max_drawdown, (peak - equity) / peak * 100)
        return round(max_drawdown, 2)

    def _sharpe(self, returns: list[float]) -> float:
        if len(returns) < 2:
            return 0.0
        sigma = pstdev(returns)
        if sigma == 0:
            return 0.0
        return round((mean(returns) / sigma) * math.sqrt(len(returns)), 4)

    def _monte_carlo(self, pnl_values: list[float], starting_equity: float) -> dict[str, float]:
        if not pnl_values:
            return {"min": round(starting_equity, 2), "median": round(starting_equity, 2), "max": round(starting_equity, 2)}
        simulations = []
        rng = random.Random(42)
        for _ in range(200):
            equity = starting_equity
            randomized = pnl_values[:]
            rng.shuffle(randomized)
            for pnl in randomized:
                equity += pnl
            simulations.append(round(equity, 2))
        simulations.sort()
        return {
            "min": simulations[0],
            "median": simulations[len(simulations) // 2],
            "max": simulations[-1],
        }


backtest_service = BacktestService()
