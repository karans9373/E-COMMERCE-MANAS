# Backtesting

## Purpose

The backtesting engine now uses deterministic historical candle replay instead of random trade outcomes.

## Data Sources

- `auto`: try local CSV first, then Yahoo Finance, then synthetic fallback
- `csv`: use files in `data/historical/`
- `yfinance`: download historical candles for supported symbols
- `synthetic`: use generated candles for development only

## Supported Symbol Mapping

- `XAUUSD` -> `GC=F` (gold futures proxy)
- `BTCUSD` -> `BTC-USD`
- `NSE:RELIANCE` -> `RELIANCE.NS`
- `NSE:BANKNIFTY` -> `^NSEBANK`

## API

`POST /api/v1/backtest/run`

Example payload:

```json
{
  "symbol": "BTCUSD",
  "market": "crypto",
  "timeframe": "1h",
  "bars": 500,
  "strategy_name": "smc_confluence",
  "source": "auto",
  "starting_equity": 100000,
  "risk_percent": 0.5,
  "max_hold_bars": 24,
  "slippage_bps": 2
}
```

## Notes

- This still does not guarantee profit.
- Results are only as good as the historical data quality and execution assumptions.
- Use `csv` or `yfinance` for meaningful validation. Avoid `synthetic` for decision-making.
