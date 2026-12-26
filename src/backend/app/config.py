from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration read from environment variables. Nothing secret has a default (NFR-03, NFR-04)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: SecretStr
    session_minutes: int = Field(default=480, gt=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
