from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProcessingSettings(BaseSettings):
    """Token shared with workers; in AWS both sides read it from Secrets Manager."""

    WORKER_TOKEN: SecretStr | None = None

    model_config = SettingsConfigDict(env_prefix="PROCESSING_", env_file=(".env", ".env.local"), extra="ignore")


@lru_cache
def get_processing_settings() -> ProcessingSettings:
    return ProcessingSettings()
