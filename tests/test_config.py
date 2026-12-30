"""Settings parsing from environment variables."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from leads_bot.config import Settings


def test_settings_parse_admin_ids_and_db_path(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "42:TEST")
    monkeypatch.setenv("ADMIN_IDS", "111, 222")
    monkeypatch.setenv("DB_PATH", "data/custom.db")
    monkeypatch.setenv("LOG_LEVEL", "debug")

    settings = Settings(_env_file=None)

    assert settings.bot_token == "42:TEST"
    assert settings.admin_ids == [111, 222]
    assert settings.admin_id_set == frozenset({111, 222})
    assert settings.db_path == Path("data/custom.db")
    assert settings.log_level == "DEBUG"


def test_settings_require_bot_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
