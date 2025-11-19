from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BEAT_SUITE_", env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Beat Suite Backend"
    control_interval_seconds: int = 45
    langchain_model: str = "gpt-4o-mini"
    google_agent_project: str | None = None
    google_agent_location: str | None = None
    google_agent_id: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
