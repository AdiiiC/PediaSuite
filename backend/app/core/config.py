from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment / .env file.

    SECRET_KEY must be overridden in any non-local environment.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "PediaSuite"
    environment: str = Field(default="development")
    debug: bool = Field(default=False)

    # Security
    secret_key: str = Field(
        default="CHANGE_ME_INSECURE_DEV_KEY_DO_NOT_USE_IN_PROD",
        min_length=16,
    )
    access_token_expire_minutes: int = Field(default=30, ge=1, le=720)
    algorithm: str = "HS256"

    # CORS: explicit allow-list, never "*"
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )

    # Rate limiting (requests / window)
    rate_limit_default: str = "100/minute"
    rate_limit_auth: str = "5/minute"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"production", "prod"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
