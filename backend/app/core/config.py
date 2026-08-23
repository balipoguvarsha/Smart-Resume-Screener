"""
Application configuration management using Pydantic Settings.
Reads environment variables from .env or system environment with clean defaults.
"""
from functools import lru_cache
from typing import List, Literal, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application settings
    APP_NAME: str = "Smart Resume Screener"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    # Database
    DATABASE_URL: str = "sqlite:///./resume_screener.db"

    # LLM Settings
    LLM_PROVIDER: Literal["mock", "gemini", "openai"] = "mock"
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"
    OPENAI_MODEL: str = "gpt-4o-mini"
    LLM_TIMEOUT_SECONDS: int = 30
    LLM_MAX_RETRIES: int = 2

    # Scoring Weights (Must sum to 1.0)
    BASELINE_WEIGHT: float = 0.30
    SEMANTIC_WEIGHT: float = 0.70

    # Decision Thresholds (0 - 100)
    SHORTLIST_THRESHOLD: float = 75.0
    REVIEW_THRESHOLD: float = 55.0

    # File Upload Restrictions
    MAX_UPLOAD_SIZE_MB: int = 15
    ALLOWED_EXTENSIONS: str = ".pdf"

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def allowed_extensions_list(self) -> List[str]:
        return [ext.strip().lower() for ext in self.ALLOWED_EXTENSIONS.split(",") if ext.strip()]

    @field_validator("BASELINE_WEIGHT", "SEMANTIC_WEIGHT")
    @classmethod
    def validate_weights(cls, v: float) -> float:
        if not (0.0 <= v <= 1.0):
            raise ValueError("Scoring weights must be between 0.0 and 1.0")
        return v


@lru_cache()
def get_settings() -> Settings:
    """Returns cached instance of the settings singleton."""
    return Settings()
