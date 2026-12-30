"""Shared fixtures. Tests never call the Telegram API."""

from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from leads_bot.db.repository import LeadRepository


@pytest.fixture
async def repo(tmp_path: Path) -> AsyncIterator[LeadRepository]:
    repository = LeadRepository(tmp_path / "leads.db")
    await repository.connect()
    try:
        yield repository
    finally:
        await repository.close()
