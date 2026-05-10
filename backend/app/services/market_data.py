import asyncio
from random import uniform

import pandas as pd

from app.core.logging import logger


class MarketDataService:
    def __init__(self) -> None:
        self._running = False
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        self._running = True
        self._task = asyncio.create_task(self._heartbeat())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()

    async def _heartbeat(self) -> None:
        while self._running:
            logger.debug("Market data heartbeat alive")
            await asyncio.sleep(10)

    async def get_candles(self, symbol: str, timeframe: str, limit: int = 250) -> pd.DataFrame:
        base = self._base_price(symbol)
        rows = []
        price = base
        for _ in range(limit):
            move = uniform(-1.8, 2.2)
            open_price = price
            close_price = max(1.0, price + move)
            high = max(open_price, close_price) + uniform(0.1, 1.2)
            low = min(open_price, close_price) - uniform(0.1, 1.2)
            volume = abs(uniform(5000, 25000))
            rows.append(
                {
                    "open": open_price,
                    "high": high,
                    "low": low,
                    "close": close_price,
                    "volume": volume,
                }
            )
            price = close_price

        frame = pd.DataFrame(rows)
        frame["timeframe"] = timeframe
        frame["symbol"] = symbol
        return frame

    def _base_price(self, symbol: str) -> float:
        normalized = symbol.upper()
        if "XAU" in normalized:
            return 2350.0
        if "BTC" in normalized:
            return 64500.0
        if "BANKNIFTY" in normalized:
            return 48200.0
        if "RELIANCE" in normalized:
            return 2950.0
        if "USDINR" in normalized:
            return 83.2
        return 100 + len(symbol) * 3


market_data_service = MarketDataService()
