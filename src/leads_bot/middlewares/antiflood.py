"""Simple per-user anti-flood middleware."""

from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

from leads_bot.texts import THROTTLE_NOTICE

logger = logging.getLogger(__name__)


class ThrottlingMiddleware(BaseMiddleware):
    """Drop events that arrive faster than the configured interval."""

    def __init__(self, rate: float = 0.6) -> None:
        self.rate = max(rate, 0.0)
        self._last_seen: dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user_id = _extract_user_id(event)
        if user_id is None or self.rate <= 0:
            return await handler(event, data)

        now = time.monotonic()
        previous = self._last_seen.get(user_id)
        if previous is not None and now - previous < self.rate:
            logger.info("Throttled user %s", user_id)
            await _notify_throttled(event)
            return None

        self._last_seen[user_id] = now
        return await handler(event, data)


def _extract_user_id(event: TelegramObject) -> int | None:
    if isinstance(event, Message) and event.from_user:
        return event.from_user.id
    if isinstance(event, CallbackQuery) and event.from_user:
        return event.from_user.id
    return None


async def _notify_throttled(event: TelegramObject) -> None:
    try:
        if isinstance(event, CallbackQuery):
            await event.answer(THROTTLE_NOTICE, show_alert=False)
        elif isinstance(event, Message):
            await event.answer(THROTTLE_NOTICE)
    except Exception:
        logger.debug("Could not send throttle notice", exc_info=True)
