"""Catch unexpected handler errors and keep the bot responsive."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

from leads_bot.texts import GENERIC_ERROR

logger = logging.getLogger(__name__)


class ErrorMiddleware(BaseMiddleware):
    """Log handler exceptions and send a short apology to the user."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        try:
            return await handler(event, data)
        except Exception:
            logger.exception("Unhandled error while processing %s", type(event).__name__)
            await _notify_user(event)
            return None


async def _notify_user(event: TelegramObject) -> None:
    try:
        if isinstance(event, CallbackQuery):
            await event.answer(GENERIC_ERROR, show_alert=True)
            if event.message:
                await event.message.answer(GENERIC_ERROR)
        elif isinstance(event, Message):
            await event.answer(GENERIC_ERROR)
    except Exception:
        logger.debug("Could not send error notice", exc_info=True)
