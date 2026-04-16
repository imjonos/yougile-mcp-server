"""Tests for application settings."""

from pathlib import Path

import pytest

from yougile_mcp_server.config import Settings
from yougile_mcp_server.errors import ConfigurationError
from yougile_mcp_server.server import load_settings


def test_settings_read_values_from_env_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(
            [
                "YOUGILE_API_KEY=test-token",
                "YOUGILE_BASE_URL=https://example.test/api-v2",
                "YOUGILE_TIMEOUT_SECONDS=15",
            ]
        ),
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)

    assert settings.yougile_api_key == "test-token"
    assert settings.yougile_base_url == "https://example.test/api-v2"
    assert settings.yougile_timeout_seconds == 15


def test_load_settings_raises_readable_error_when_token_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("YOUGILE_API_KEY", raising=False)
    monkeypatch.delenv("YOUGILE_BASE_URL", raising=False)
    monkeypatch.delenv("YOUGILE_TIMEOUT_SECONDS", raising=False)

    from yougile_mcp_server import config

    config.get_settings.cache_clear()

    with pytest.raises(ConfigurationError) as exc_info:
        load_settings()

    assert "YOUGILE_API_KEY is required" in str(exc_info.value)
