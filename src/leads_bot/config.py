"""Application settings loaded from environment variables and .env."""

from pathlib import Path
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration. Secrets stay in the environment, never in source."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    bot_token: str = Field(alias="BOT_TOKEN")
    admin_ids: Annotated[list[int], NoDecode] = Field(default_factory=list, alias="ADMIN_IDS")
    db_path: Path = Field(default=Path("data/leads.db"), alias="DB_PATH")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    throttle_rate: float = Field(default=0.6, alias="THROTTLE_RATE")

    @field_validator("admin_ids", mode="before")
    @classmethod
    def parse_admin_ids(cls, value: object) -> list[int]:
        if value is None or value == "":
            return []
        if isinstance(value, int):
            return [value]
        if isinstance(value, list):
            return [int(item) for item in value]
        parts = [part.strip() for part in str(value).split(",") if part.strip()]
        return [int(part) for part in parts]

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        return value.upper()

    @property
    def admin_id_set(self) -> frozenset[int]:
        return frozenset(self.admin_ids)


def load_settings() -> Settings:
    """Load settings from the environment. Raises if BOT_TOKEN is missing."""
    return Settings()
