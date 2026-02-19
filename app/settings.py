from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_ENV: str = "dev"
    APP_NAME: str = "pcca-app"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str

    APP_SECRET_KEY: str = "change_me"

    # Optional: later, notify telegram assistant
    PCCA_ASSISTANT_WEBHOOK_URL: str | None = None
    PCCA_ASSISTANT_WEBHOOK_TOKEN: str | None = None


settings = Settings()
