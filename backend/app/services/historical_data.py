from pathlib import Path

import pandas as pd
from tenacity import retry, stop_after_attempt, wait_fixed

from app.core.logging import logger
from app.services.market_data import market_data_service


class HistoricalDataService:
    def __init__(self) -> None:
        self.base_dir = Path(__file__).resolve().parents[3] / "data" / "historical"
        self.symbol_map = {
            "XAUUSD": "GC=F",
            "BTCUSD": "BTC-USD",
            "NSE:RELIANCE": "RELIANCE.NS",
            "NSE:BANKNIFTY": "^NSEBANK",
        }
        self.interval_map = {
            "5m": "5m",
            "15m": "15m",
            "30m": "30m",
            "1h": "60m",
            "4h": "1h",
            "1d": "1d",
        }
        self.period_map = {
            "5m": "60d",
            "15m": "60d",
            "30m": "60d",
            "1h": "730d",
            "4h": "730d",
            "1d": "10y",
        }

    async def load(
        self,
        symbol: str,
        timeframe: str,
        bars: int,
        source: str = "auto",
    ) -> tuple[pd.DataFrame, dict]:
        if source not in {"auto", "csv", "yfinance", "synthetic"}:
            raise ValueError("Unsupported historical data source")

        if source in {"auto", "csv"}:
            csv_frame = self._load_csv(symbol)
            if csv_frame is not None:
                return self._trim(csv_frame, bars), {"source": "csv", "symbol": symbol}
            if source == "csv":
                raise FileNotFoundError(f"No CSV dataset found for {symbol}")

        if source in {"auto", "yfinance"}:
            yf_frame = self._load_yfinance(symbol, timeframe)
            if yf_frame is not None and not yf_frame.empty:
                return self._trim(yf_frame, bars), {"source": "yfinance", "symbol": self._map_symbol(symbol)}
            if source == "yfinance":
                raise RuntimeError(f"Unable to download historical data for {symbol}")

        synthetic = await market_data_service.get_candles(symbol, timeframe, bars)
        return self._trim(synthetic, bars), {"source": "synthetic", "symbol": symbol}

    def _load_csv(self, symbol: str) -> pd.DataFrame | None:
        if not self.base_dir.exists():
            return None

        normalized = symbol.upper().replace(":", "_").replace("/", "_")
        candidates = [
            self.base_dir / f"{normalized}.csv",
            self.base_dir / f"{normalized.lower()}.csv",
        ]
        for candidate in candidates:
            if candidate.exists():
                frame = pd.read_csv(candidate)
                return self._normalize(frame)
        return None

    @retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=False)
    def _download_with_yfinance(self, mapped_symbol: str, interval: str, period: str) -> pd.DataFrame | None:
        try:
            import yfinance as yf
        except ImportError:
            logger.warning("yfinance not installed, skipping remote historical download")
            return None

        frame = yf.download(mapped_symbol, period=period, interval=interval, auto_adjust=False, progress=False)
        if frame is None or frame.empty:
            return None
        if isinstance(frame.columns, pd.MultiIndex):
            frame.columns = [col[0] for col in frame.columns]
        frame = frame.reset_index()
        return self._normalize(frame)

    def _load_yfinance(self, symbol: str, timeframe: str) -> pd.DataFrame | None:
        interval = self.interval_map.get(timeframe, "1h")
        period = self.period_map.get(timeframe, "730d")
        mapped = self._map_symbol(symbol)
        return self._download_with_yfinance(mapped, interval, period)

    def _map_symbol(self, symbol: str) -> str:
        return self.symbol_map.get(symbol.upper(), symbol)

    def _normalize(self, frame: pd.DataFrame) -> pd.DataFrame:
        working = frame.copy()
        if "Adj Close" in working.columns and "Close" in working.columns:
            working = working.drop(columns=["Adj Close"])
        renamed = working.rename(
            columns={
                "Datetime": "timestamp",
                "Date": "timestamp",
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Adj Close": "close",
                "Volume": "volume",
            }
        )
        required = ["open", "high", "low", "close"]
        missing = [column for column in required if column not in renamed.columns]
        if missing:
            raise ValueError(f"Historical data missing required columns: {missing}")

        if "volume" not in renamed.columns:
            renamed["volume"] = 0.0
        if "timestamp" not in renamed.columns:
            renamed["timestamp"] = range(1, len(renamed) + 1)

        normalized = renamed[["timestamp", "open", "high", "low", "close", "volume"]].copy()
        normalized = normalized.dropna(subset=["open", "high", "low", "close"]).reset_index(drop=True)
        return normalized

    def _trim(self, frame: pd.DataFrame, bars: int) -> pd.DataFrame:
        trimmed = frame.tail(bars).copy().reset_index(drop=True)
        return trimmed


historical_data_service = HistoricalDataService()
