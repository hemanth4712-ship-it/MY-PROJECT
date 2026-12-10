from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
ROOT_DIR = BASE_DIR.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    app_name: str = "RESQ AI"
    app_env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    # Default local SQLite fallback if PostgreSQL URL is not supplied; Docker/Prod sets PostgreSQL.
    database_url: str = f"sqlite:///{(BASE_DIR / 'resq_ai.db').as_posix()}"

    jwt_secret_key: str = "dev-insecure-change-me-in-production-resq-ai-2026"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 720
    rate_limit_requests_per_minute: int = 240

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    openweather_api_key: str = ""
    osrm_base_url: str = "https://router.project-osrm.org"

    model_config = SettingsConfigDict(
        env_file=(str(ROOT_DIR / ".env"), str(BASE_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()
