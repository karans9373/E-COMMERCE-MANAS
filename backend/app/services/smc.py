from dataclasses import dataclass

import pandas as pd


@dataclass
class SMCFeatures:
    bos: bool
    choch: bool
    liquidity_sweep: bool
    fair_value_gap: bool
    premium_zone: bool
    discount_zone: bool
    inducement: bool
    order_block_strength: float


def extract_smc_features(frame: pd.DataFrame) -> SMCFeatures:
    closes = frame["close"]
    highs = frame["high"]
    lows = frame["low"]
    midpoint = (highs.max() + lows.min()) / 2
    last_close = closes.iloc[-1]
    prev_close = closes.iloc[-5] if len(closes) >= 5 else closes.iloc[0]
    last_high = highs.iloc[-1]
    last_low = lows.iloc[-1]

    bos = last_close > highs.iloc[-10:-1].max() if len(frame) > 12 else False
    choch = last_close < lows.iloc[-10:-1].min() if len(frame) > 12 else False
    liquidity_sweep = last_high > highs.iloc[-6:-1].max() and last_close < last_high
    fair_value_gap = lows.iloc[-2] > highs.iloc[-4] if len(frame) > 4 else False
    premium_zone = last_close > midpoint
    discount_zone = last_close < midpoint
    inducement = abs(last_close - prev_close) < frame["close"].std()
    order_block_strength = float((frame["volume"].tail(5).mean() / frame["volume"].mean()).clip(0.5, 2.5))

    return SMCFeatures(
        bos=bos,
        choch=choch,
        liquidity_sweep=liquidity_sweep,
        fair_value_gap=fair_value_gap,
        premium_zone=premium_zone,
        discount_zone=discount_zone,
        inducement=inducement,
        order_block_strength=order_block_strength,
    )
