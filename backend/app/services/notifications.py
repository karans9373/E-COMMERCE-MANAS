from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()


class NotificationService:
    async def send_telegram(self, message: str) -> None:
        if not settings.telegram_bot_token or not settings.telegram_chat_id:
            logger.warning(f"Telegram not configured. Message buffered: {message}")
            return
        logger.info(f"Telegram notification queued: {message}")

    async def voice_alert(self, message: str) -> None:
        logger.info(f"Voice alert: {message}")


notification_service = NotificationService()
