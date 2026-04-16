"""Application settings loaded from environment variables."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the YouGile MCP server."""

    yougile_api_key: str = Field(..., min_length=1)
    yougile_base_url: str = "https://ru.yougile.com/api-v2"
    yougile_timeout_seconds: float = Field(default=20.0, gt=0)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache application settings."""

    return Settings()
