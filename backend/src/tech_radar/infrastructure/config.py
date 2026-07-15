from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from tech_radar.domain.entities import DomainKeywordProfile, TopicProfile
from tech_radar.domain.value_objects import TechDomain

_DEFAULT_AI_KEYWORDS = (
    "large language model,transformer,reinforcement learning,neural network,"
    "generative model,foundation model,diffusion model,fine-tuning,"
    "scaling law,multimodal"
)
_DEFAULT_FUSION_KEYWORDS = (
    "nuclear fusion,tokamak,plasma confinement,stellarator,inertial confinement,"
    "fusion reactor,plasma physics,magnetic confinement,fusion energy,deuterium-tritium"
)
_DEFAULT_ROBOTICS_KEYWORDS = (
    "robot,robotic manipulation,legged locomotion,humanoid robot,motion planning,"
    "robot learning,autonomous navigation,dexterous manipulation,swarm robotics,"
    "robotic perception"
)
_DEFAULT_QUANTUM_KEYWORDS = (
    "quantum computing,qubit,quantum error correction,quantum supremacy,"
    "quantum algorithm,quantum annealing,superconducting qubit,quantum circuit,"
    "quantum advantage,trapped ion"
)

_DEFAULT_ARXIV_CATEGORIES_AI = "cs.AI,cs.LG,cs.CL"
_DEFAULT_ARXIV_CATEGORIES_FUSION = "physics.plasm-ph"
_DEFAULT_ARXIV_CATEGORIES_ROBOTICS = "cs.RO"
_DEFAULT_ARXIV_CATEGORIES_QUANTUM = "quant-ph"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://techradar:techradar@localhost:5432/tech_radar"
    )

    # Anthropic
    anthropic_api_key: str = Field(default="")
    anthropic_model_cheap: str = Field(default="claude-haiku-4-5")
    anthropic_model_capable: str = Field(default="claude-sonnet-5")
    daily_cost_budget_usd: float = Field(default=2.0)

    # Topic profile: one keyword list per watched tech domain (comma-separated).
    topic_keywords_ai: str = Field(default=_DEFAULT_AI_KEYWORDS)
    topic_keywords_nuclear_fusion: str = Field(default=_DEFAULT_FUSION_KEYWORDS)
    topic_keywords_robotics: str = Field(default=_DEFAULT_ROBOTICS_KEYWORDS)
    topic_keywords_quantum_computing: str = Field(default=_DEFAULT_QUANTUM_KEYWORDS)

    def topic_profile(self) -> TopicProfile:
        raw = {
            TechDomain.AI: self.topic_keywords_ai,
            TechDomain.NUCLEAR_FUSION: self.topic_keywords_nuclear_fusion,
            TechDomain.ROBOTICS: self.topic_keywords_robotics,
            TechDomain.QUANTUM_COMPUTING: self.topic_keywords_quantum_computing,
        }
        return TopicProfile(
            domain_profiles=[
                DomainKeywordProfile(
                    domain=domain,
                    keywords=[kw.strip() for kw in keywords.split(",") if kw.strip()],
                )
                for domain, keywords in raw.items()
            ]
        )

    # arXiv category -> domain mapping (comma-separated categories per domain).
    arxiv_categories_ai: str = Field(default=_DEFAULT_ARXIV_CATEGORIES_AI)
    arxiv_categories_nuclear_fusion: str = Field(default=_DEFAULT_ARXIV_CATEGORIES_FUSION)
    arxiv_categories_robotics: str = Field(default=_DEFAULT_ARXIV_CATEGORIES_ROBOTICS)
    arxiv_categories_quantum_computing: str = Field(default=_DEFAULT_ARXIV_CATEGORIES_QUANTUM)

    def arxiv_category_list(self) -> list[str]:
        raw = (
            f"{self.arxiv_categories_ai},{self.arxiv_categories_nuclear_fusion},"
            f"{self.arxiv_categories_robotics},{self.arxiv_categories_quantum_computing}"
        )
        seen: list[str] = []
        for cat in raw.split(","):
            cat = cat.strip()
            if cat and cat not in seen:
                seen.append(cat)
        return seen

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
    # Public POST /query triggers an LLM call per request; rate-limited
    # per client IP to bound both abuse and the resulting API cost.
    query_rate_limit_per_minute: int = Field(default=10)

    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    # Development / testing
    seed_mock_data: bool = Field(default=False)


def get_settings() -> Settings:
    return Settings()
