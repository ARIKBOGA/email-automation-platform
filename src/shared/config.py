"""Application configuration using Pydantic Settings."""

import logging
from enum import Enum
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Application environment."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ============================================================================
    # APPLICATION SETTINGS
    # ============================================================================
    APP_NAME: str = Field(default="Email Automation Platform")
    APP_VERSION: str = Field(default="0.1.0")
    ENVIRONMENT: Environment = Field(default=Environment.DEVELOPMENT)
    DEBUG: bool = Field(default=False)
    SECRET_KEY: SecretStr = Field(default="dev-key-change-in-production")

    # ============================================================================
    # API SETTINGS
    # ============================================================================
    API_HOST: str = Field(default="0.0.0.0")
    API_PORT: int = Field(default=8000)
    API_WORKERS: int = Field(default=4)
    API_RELOAD: bool = Field(default=False)
    
    @property
    def api_url(self) -> str:
        """Get API base URL."""
        if self.ENVIRONMENT == Environment.PRODUCTION:
            # In production, assumes reverse proxy handles protocol
            return "https://api.example.com"
        return f"http://{self.API_HOST}:{self.API_PORT}"

    # ============================================================================
    # DATABASE
    # ============================================================================
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/email_platform_dev"
    )
    DB_POOL_SIZE: int = Field(default=20)
    DB_POOL_MAX_OVERFLOW: int = Field(default=10)
    DB_POOL_RECYCLE: int = Field(default=3600)  # Recycle connections after 1 hour
    DB_ECHO: bool = Field(default=False)  # SQL query logging

    # ============================================================================
    # REDIS / CACHE
    # ============================================================================
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    REDIS_PASSWORD: str = Field(default="")
    REDIS_CACHE_TTL: int = Field(default=3600)  # 1 hour default TTL

    # ============================================================================
    # CELERY / TASK QUEUE
    # ============================================================================
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/1")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/2")
    CELERY_TASK_SERIALIZER: str = Field(default="json")
    CELERY_ACCEPT_CONTENT: list[str] = Field(default=["json"])
    CELERY_RESULT_SERIALIZER: str = Field(default="json")
    CELERY_TIMEZONE: str = Field(default="UTC")
    CELERY_TASK_TRACK_STARTED: bool = Field(default=True)
    CELERY_TASK_TIME_LIMIT: int = Field(default=3600)  # 1 hour
    CELERY_TASK_SOFT_TIME_LIMIT: int = Field(default=3300)  # 55 minutes

    # ============================================================================
    # EMAIL SERVICE PROVIDER (ESP)
    # ============================================================================
    # AWS SES
    AWS_REGION: str = Field(default="eu-central-1")
    AWS_ACCESS_KEY_ID: str = Field(default="")
    AWS_SECRET_ACCESS_KEY: str = Field(default="")
    
    # SendGrid
    SENDGRID_API_KEY: str = Field(default="")
    SENDGRID_ENABLED: bool = Field(default=False)

    # ============================================================================
    # TRANSLATION SERVICE
    # ============================================================================
    DEEPL_API_KEY: str = Field(default="")
    DEEPL_API_BASE_URL: str = Field(
        default="https://api-free.deepl.com/v1"
    )
    DEEPL_ENABLED: bool = Field(default=False)
    
    # Google Translate
    GOOGLE_TRANSLATE_API_KEY: str = Field(default="")
    GOOGLE_TRANSLATE_ENABLED: bool = Field(default=False)
    
    # Translation cache TTL
    TRANSLATION_CACHE_TTL: int = Field(default=2592000)  # 30 days

    # ============================================================================
    # EXTERNAL SERVICES
    # ============================================================================
    LINKEDIN_API_KEY: str = Field(default="")
    LINKEDIN_ENABLED: bool = Field(default=False)
    
    HUNTER_API_KEY: str = Field(default="")
    HUNTER_ENABLED: bool = Field(default=False)
    
    APOLLO_API_KEY: str = Field(default="")
    APOLLO_ENABLED: bool = Field(default=False)

    # ============================================================================
    # LOGGING
    # ============================================================================
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FORMAT: str = Field(default="json")  # json or text

    # ============================================================================
    # OPTIONAL: MONITORING & ERROR TRACKING
    # ============================================================================
    SENTRY_DSN: str = Field(default="")
    SENTRY_ENABLED: bool = Field(default=False)
    
    DATADOG_ENABLED: bool = Field(default=False)
    DATADOG_API_KEY: str = Field(default="")
    DATADOG_APP_KEY: str = Field(default="")

    # ============================================================================
    # COMPUTED PROPERTIES
    # ============================================================================
    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.ENVIRONMENT == Environment.PRODUCTION

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.ENVIRONMENT == Environment.DEVELOPMENT

    @property
    def is_testing(self) -> bool:
        """Check if running in test mode."""
        return self.ENVIRONMENT == "testing"

    def get_log_level(self) -> int:
        """Get logging level as integer."""
        return getattr(logging, self.LOG_LEVEL, logging.INFO)


# Global settings instance
settings = Settings()
