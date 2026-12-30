"""Import and dispatcher wiring checks without Telegram network calls."""

from pathlib import Path

import pytest

from leads_bot.bot import create_bot, create_dispatcher
from leads_bot.config import Settings
from leads_bot.db.repository import LeadRepository


@pytest.mark.asyncio
async def test_dispatcher_starts_with_dummy_token(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        BOT_TOKEN="42:TEST",
        ADMIN_IDS="1001",
        DB_PATH=tmp_path / "startup.db",
    )
    repo = LeadRepository(settings.db_path)
    await repo.connect()
    bot = create_bot(settings)
    try:
        dispatcher = create_dispatcher(settings, repo)
        assert dispatcher["repo"] is repo
        assert dispatcher["settings"] is settings
        assert {router.name for router in dispatcher.sub_routers} >= {"admin", "user"}
        assert bot.token == settings.bot_token
    finally:
        await bot.session.close()
        await repo.close()


def test_package_entrypoint_imports() -> None:
    from leads_bot.__main__ import main, run

    assert callable(main)
    assert callable(run)
