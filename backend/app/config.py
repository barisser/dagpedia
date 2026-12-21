from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "DAGpedia API"
    database_url: str = ""
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # Pluggable AI provider config
    ai_provider: str = "auto"  # auto | gemini | openai | anthropic | heuristic
    gemini_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"
    gemini_thinking_level: str = "MEDIUM"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-haiku-latest"

    # Authentication (Google Identity Services + signed HttpOnly session cookie)
    google_client_id: str = ""
    auth_secret_key: str = "dev-insecure-dagpedia-session-secret-change-in-prod"
    session_cookie_name: str = "dagpedia_session"
    session_cookie_secure: bool = False
    session_max_age_days: int = 30

    # Analytics (Google Analytics 4 Measurement ID, e.g. G-XXXXXXXXXX)
    ga_measurement_id: str = "G-K07EMBKR8M"

    # Ongoing Knowledge Pipeline (automated arXiv import, connection discovery & article enrichment)
    pipeline_auto_enabled: bool = False
    pipeline_interval_minutes: int = 360
    pipeline_cron_secret: str = ""

    @property
    def effective_database_url(self) -> str:
        if self.database_url:
            # Normalize postgres:// to postgresql+psycopg:// for SQLAlchemy 2
            url = self.database_url
            if url.startswith("postgres://"):
                url = "postgresql+psycopg://" + url[len("postgres://") :]
            elif url.startswith("postgresql://") and "+psycopg" not in url:
                url = "postgresql+psycopg://" + url[len("postgresql://") :]
            return url
        return "sqlite:///./learngraph_dev.db"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
