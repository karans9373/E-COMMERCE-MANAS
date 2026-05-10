# Architecture Overview

## Core Domains

- `market_data`: live feeds, snapshots, caching, normalization
- `strategy`: SMC, indicators, multi-timeframe confluence
- `ai`: regime classification, quality scoring, adaptive feedback
- `risk`: lot sizing, drawdown control, news/session/correlation filters
- `execution`: broker routing, slippage control, duplicate prevention, lifecycle management
- `portfolio`: PnL, exposure, account state, equity curve
- `backtest`: replay, metrics, Monte Carlo, walk-forward workflow
- `notifications`: alerts, voice, Telegram, mobile-ready abstraction

## Runtime Flow

1. Market feed updates watchlists.
2. Scanner computes technical and SMC signals.
3. AI layer produces trade-quality score and regime labels.
4. Risk engine applies hard filters and sizes the trade.
5. Execution engine routes through selected broker.
6. Trade manager updates stops, partial exits, and safe-mode checks.
7. Journal and analytics modules store outcomes for learning and review.

## Safety Model

- Trading halts on drawdown, disconnects, or abnormal volatility
- Duplicate signal suppression prevents overtrading
- Session, news, and correlation filters reduce low-quality participation
- Manual override and kill switch available at all times

## Scalability

- FastAPI service split supports future worker queues
- Strategy plugin interfaces support custom deployments
- Broker and notification adapters remain isolated behind abstractions
