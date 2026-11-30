from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class PipelineSettings(BaseSettings):
    DEBUG: bool = False

    STORAGE_BACKEND: Literal["local", "s3"] = "local"
    LOCAL_STORAGE_ROOT: str = "./.data"
    S3_BUCKET: str | None = None

    RESULTS_BACKEND: Literal["storage", "processing_api"] = "storage"
    PROCESSING_API_URL: str | None = None
    WORKER_TOKEN: SecretStr | None = None

    LLM_PROVIDER: Literal["fake", "anthropic"]
    LLM_MAX_ATTEMPTS: int = 3

    BENCH_QUEUE_URL: str | None = None
    BENCH_WAIT_SECONDS: int = 20

    model_config = SettingsConfigDict(
        env_prefix="PIPELINE_",
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> PipelineSettings:
    """Build settings on first call at process start, never at import time."""
    return PipelineSettings()
