"""Bot and dispatcher factories. Safe to import without a live Telegram token."""

from __future__ import annotations

import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from leads_bot.config import Settings
from leads_bot.db.repository import LeadRepository
from leads_bot.middlewares.antiflood import ThrottlingMiddleware
from leads_bot.middlewares.errors import ErrorMiddleware
from leads_bot.routers.admin import router as admin_router
from leads_bot.routers.user import router as user_router

logger = logging.getLogger(__name__)


def create_bot(settings: Settings) -> Bot:
    return Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher(settings: Settings, repo: LeadRepository) -> Dispatcher:
    dispatcher = Dispatcher(storage=MemoryStorage())
    dispatcher["settings"] = settings
    dispatcher["repo"] = repo

    dispatcher.update.outer_middleware(ErrorMiddleware())
    dispatcher.update.outer_middleware(ThrottlingMiddleware(rate=settings.throttle_rate))

    dispatcher.include_router(admin_router)
    dispatcher.include_router(user_router)
    logger.info("Dispatcher configured with user and admin routers")
    return dispatcher
