"""
Middleware: логирование и антиспам.
"""
import time
from collections import defaultdict
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update

from config import settings
from logger import logger


class LoggingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        update: Update = data.get("event_update") or event
        user = None
        if hasattr(update, "event") and update.event and hasattr(update.event, "from_user"):
            user = update.event.from_user
        elif hasattr(event, "from_user"):
            user = event.from_user

        user_id = user.id if user else "system"
        event_type = (
            type(update.event).__name__
            if hasattr(update, "event") and update.event
            else type(event).__name__
        )
        logger.debug(f"Update [{event_type}] от user_id={user_id}")
        return await handler(event, data)


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self) -> None:
        self._last_request: Dict[int, float] = defaultdict(float)

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = None
        if hasattr(event, "from_user"):
            user = event.from_user

        if user:
            now = time.monotonic()
            elapsed = now - self._last_request[user.id]
            if elapsed < settings.THROTTLE_RATE_SECONDS:
                logger.debug(f"Throttle: user_id={user.id} ({elapsed:.2f}s)")
                return None
            self._last_request[user.id] = now

        return await handler(event, data)
