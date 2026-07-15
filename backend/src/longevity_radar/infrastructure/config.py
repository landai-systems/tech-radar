from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://longevity:longevity@localhost:5432/longevity_radar"
    )

    # Anthropic
    anthropic_api_key: str = Field(default="")
    anthropic_model_cheap: str = Field(default="claude-haiku-4-5")
    anthropic_model_capable: str = Field(default="claude-sonnet-5")
    daily_cost_budget_usd: float = Field(default=2.0)

    # NCBI E-utilities (PubMed)
    ncbi_email: str = Field(default="")
    ncbi_api_key: str = Field(default="")

    # Topic profile
    topic_keywords: str = Field(
        default=(
            "aging,senescence,senolytics,NAD+,epigenetic clock,biomarkers of aging,"
            "mTOR,rapamycin,cellular reprogramming,autophagy"
        )
    )

    def topic_keyword_list(self) -> list[str]:
        return [kw.strip() for kw in self.topic_keywords.split(",") if kw.strip()]

    # Embeddings
    embedding_model_name: str = Field(default="BAAI/bge-small-en-v1.5")

    # Scheduler
    enable_scheduler: bool = Field(default=True)
    schedule_cron: str = Field(default="0 6 * * *")
    ingestion_lookback_hours: int = Field(default=48)

    # Delivery
    enable_telegram_delivery: bool = Field(default=False)
    telegram_bot_token: str = Field(default="")
    telegram_chat_id: str = Field(default="")

    # API
    cors_origins: str = Field(default="http://localhost:5173")
    internal_api_key: str = Field(default="")

    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    # Development / testing
    seed_mock_data: bool = Field(default=False)


def get_settings() -> Settings:
    return Settings()
