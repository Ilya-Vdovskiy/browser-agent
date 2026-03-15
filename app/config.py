from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    openai_model: str = Field("gpt-5", alias="OPENAI_MODEL")

    browser_profile_dir: Path = Field(
        default=Path("./data/browser-profile"),
        alias="BROWSER_PROFILE_DIR",
    )
    screenshots_dir: Path = Field(
        default=Path("./data/screenshots"),
        alias="SCREENSHOTS_DIR",
    )

    start_url: str = Field("https://example.com", alias="START_URL")
    headless: bool = Field(False, alias="HEADLESS")
    slow_mo_ms: int = Field(150, alias="SLOW_MO_MS")
    viewport_width: int = Field(1440, alias="VIEWPORT_WIDTH")
    viewport_height: int = Field(960, alias="VIEWPORT_HEIGHT")

    max_snapshot_text_chars: int = Field(2000, alias="MAX_SNAPSHOT_TEXT_CHARS")
    max_history_items: int = Field(8, alias="MAX_HISTORY_ITEMS")


settings = Settings()