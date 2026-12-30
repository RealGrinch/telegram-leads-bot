"""Process entrypoint: load config, connect SQLite and start polling."""

from __future__ import annotations

import asyncio
import logging

from leads_bot.bot import create_bot, create_dispatcher
from leads_bot.config import load_settings
from leads_bot.db.repository import LeadRepository
from leads_bot.logging_setup import setup_logging

logger = logging.getLogger(__name__)


async def run() -> None:
    settings = load_settings()
    setup_logging(settings.log_level)

    repo = LeadRepository(settings.db_path)
    await repo.connect()

    bot = create_bot(settings)
    dispatcher = create_dispatcher(settings, repo)

    logger.info("Bot started")
    try:
        await dispatcher.start_polling(bot, settings=settings, repo=repo)
    finally:
        await bot.session.close()
        await repo.close()
        logger.info("Bot stopped")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
