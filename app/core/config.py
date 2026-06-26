"""Application configuration using pydantic-settings for validation and env var loading."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration — all values can be overridden via environment variables."""

    # General
    app_name: str = "python-microservice-nfr"
    app_version: str = "0.1.0"
    environment: str = Field(
        default="development", description="development | staging | production"
    )
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    log_level: str = "INFO"

    # Database
    database_url: str = "sqlite+aiosqlite:///./app.db"
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_timeout: int = 30
    db_pool_recycle: int = 1800
    db_echo: bool = False

    # Redis / caching
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl_seconds: int = 300
    cache_enabled: bool = False

    # Security
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    allowed_origins: list[str] = ["*"]

    # Rate limiting
    rate_limit_default: str = "60/minute"
    rate_limit_enabled: bool = True

    # Circuit breaker
    cb_fail_max: int = 5
    cb_reset_timeout: int = 30

    # Metrics
    metrics_enabled: bool = True

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
