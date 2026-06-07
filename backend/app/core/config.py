from __future__ import annotations

from typing import Annotated, Any

from pydantic import AnyHttpUrl, Field
from pydantic.functional_validators import BeforeValidator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _parse_cors_origins(v: Any) -> list[str]:
    if v is None:
        return ["*"]
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    s = str(v).strip()
    if not s:
        return ["*"]
    if s == "*":
        return ["*"]
    return [part.strip() for part in s.split(",") if part.strip()]


class Settings(BaseSettings):
    """
    Environment-driven configuration.
    Uses explicit aliases so config works with typical UPPERCASE env vars.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
        populate_by_name=True,
    )

    service_name: str = Field(default="backend", validation_alias="SERVICE_NAME")
    host: str = Field(default="0.0.0.0", validation_alias="HOST")
    port: int = Field(default=8000, validation_alias="PORT")

    ai_service_url: Annotated[AnyHttpUrl, Field(validation_alias="AI_SERVICE_URL")] = "http://localhost:8001"
    request_timeout_s: float = Field(default=10.0, validation_alias="REQUEST_TIMEOUT_S")

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/stockai",
        validation_alias="DATABASE_URL",
    )

    redis_url: str = Field(default="redis://localhost:6379/0", validation_alias="REDIS_URL")
    celery_broker_url: str = Field(default="redis://localhost:6379/0", validation_alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://localhost:6379/1", validation_alias="CELERY_RESULT_BACKEND")

    cors_origins: Annotated[list[str], BeforeValidator(_parse_cors_origins)] = Field(
        default=["*"], validation_alias="CORS_ORIGINS"
    )
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")

    sentiment_model_name: str = Field(default="ProsusAI/finbert", validation_alias="SENTIMENT_MODEL_NAME")
    sentiment_device: str = Field(default="cpu", validation_alias="SENTIMENT_DEVICE")
    sentiment_use_finbert: bool = Field(default=True, validation_alias="SENTIMENT_USE_FINBERT")
    sentiment_max_tokens: int = Field(default=512, validation_alias="SENTIMENT_MAX_TOKENS")
    sentiment_article_limit: int = Field(default=10, validation_alias="SENTIMENT_ARTICLE_LIMIT")


settings = Settings()

