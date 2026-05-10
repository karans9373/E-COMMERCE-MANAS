from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.core.config import get_settings

settings = get_settings()


@dataclass
class NewsEvent:
    title: str
    impact: str
    scheduled_at: datetime
    symbol_scope: list[str]


class NewsGuardService:
    def upcoming_events(self) -> list[NewsEvent]:
        now = datetime.now(UTC).replace(tzinfo=None)
        return [
            NewsEvent(
                title="US CPI",
                impact="high",
                scheduled_at=now + timedelta(minutes=35),
                symbol_scope=["USD", "XAUUSD", "BTCUSDT"],
            ),
            NewsEvent(
                title="RBI Policy Commentary",
                impact="medium",
                scheduled_at=now + timedelta(minutes=90),
                symbol_scope=["USDINR", "NIFTY", "BANKNIFTY"],
            ),
        ]

    def can_trade(self, symbol: str) -> tuple[bool, list[str]]:
        reasons: list[str] = []
        now = datetime.now(UTC).replace(tzinfo=None)
        for event in self.upcoming_events():
            minutes = abs((event.scheduled_at - now).total_seconds()) / 60
            if minutes <= settings.news_guard_minutes and any(scope in symbol for scope in event.symbol_scope):
                reasons.append(f"News guard active for {event.title}")
        return len(reasons) == 0, reasons


news_guard_service = NewsGuardService()
