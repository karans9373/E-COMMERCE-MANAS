import asyncio

from app.core.logging import logger


class SafetyMonitor:
    def __init__(self) -> None:
        self.safe_mode = False
        self.kill_reason = ""
        self._running = False
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        self._running = True
        self._task = asyncio.create_task(self._watchdog())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()

    async def _watchdog(self) -> None:
        while self._running:
            await asyncio.sleep(15)

    async def engage_kill_switch(self, reason: str) -> None:
        self.safe_mode = True
        self.kill_reason = reason
        logger.error(f"Kill switch engaged: {reason}")

    async def release_safe_mode(self) -> None:
        self.safe_mode = False
        self.kill_reason = ""
        logger.warning("Safe mode released")


safety_monitor = SafetyMonitor()
