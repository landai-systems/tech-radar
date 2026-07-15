from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import httpx
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from tech_radar.application.budget import TokenCostBudget
from tech_radar.application.ports.delivery import DeliveryChannel
from tech_radar.application.ports.embedding import EmbeddingProvider
from tech_radar.application.ports.ingestion import IngestionSource
from tech_radar.application.ports.llm import LLMProvider
from tech_radar.application.ports.repository import DigestRepository, PaperRepository
from tech_radar.application.ports.vector_store import VectorStore
from tech_radar.application.use_cases.answer_query import AnswerQuery
from tech_radar.application.use_cases.appraise_papers import AppraiseStudies
from tech_radar.application.use_cases.filter_relevant_papers import FilterRelevantPapers
from tech_radar.application.use_cases.generate_digest import GenerateDigest
from tech_radar.application.use_cases.index_papers import IndexPapers
from tech_radar.application.use_cases.ingest_daily_papers import IngestDailyPapers
from tech_radar.application.use_cases.run_daily_pipeline import RunDailyPipeline
from tech_radar.domain.entities import TopicProfile
from tech_radar.infrastructure.config import Settings
from tech_radar.infrastructure.delivery.noop_channel import NoopDeliveryChannel
from tech_radar.infrastructure.delivery.telegram_channel import TelegramDeliveryChannel
from tech_radar.infrastructure.embeddings.fastembed_provider import FastEmbedProvider
from tech_radar.infrastructure.ingestion.arxiv_source import ArxivSource
from tech_radar.infrastructure.llm.anthropic_provider import AnthropicLLMProvider
from tech_radar.infrastructure.persistence.database import create_engine, create_session_factory
from tech_radar.infrastructure.persistence.digest_repository import SqlAlchemyDigestRepository
from tech_radar.infrastructure.persistence.paper_repository import SqlAlchemyPaperRepository
from tech_radar.infrastructure.persistence.vector_store import PgVectorStore
from tech_radar.infrastructure.security.rate_limiter import InMemoryRateLimiter

_USER_AGENT = "tech-radar/0.1 (personal research digest)"


@dataclass
class Container:
    """Composition root: the one place concrete infrastructure classes are
    constructed and handed to application use cases through their ports."""

    settings: Settings
    engine: AsyncEngine
    session_factory: async_sessionmaker
    http_client: httpx.AsyncClient
    paper_repository: PaperRepository
    digest_repository: DigestRepository
    vector_store: VectorStore
    embedding_provider: EmbeddingProvider
    llm_provider: LLMProvider
    delivery_channel: DeliveryChannel
    topic_profile: TopicProfile
    query_rate_limiter: InMemoryRateLimiter

    async def aclose(self) -> None:
        await self.http_client.aclose()
        await self.engine.dispose()

    def build_ingestion_sources(self) -> list[IngestionSource]:
        return [ArxivSource(self.http_client, categories=self.settings.arxiv_category_list())]

    def build_daily_pipeline(self) -> RunDailyPipeline:
        budget = TokenCostBudget(self.settings.daily_cost_budget_usd)
        since = datetime.now(timezone.utc) - timedelta(hours=self.settings.ingestion_lookback_hours)
        return RunDailyPipeline(
            ingest=IngestDailyPapers(self.build_ingestion_sources(), self.paper_repository),
            filter_relevant=FilterRelevantPapers(self.topic_profile, self.llm_provider, budget),
            index=IndexPapers(self.embedding_provider, self.vector_store),
            appraise=AppraiseStudies(self.llm_provider, budget),
            generate_digest=GenerateDigest(self.llm_provider, budget),
            digest_repository=self.digest_repository,
            delivery=self.delivery_channel,
            budget=budget,
            since=since,
        )

    def build_answer_query(self) -> AnswerQuery:
        budget = TokenCostBudget(self.settings.daily_cost_budget_usd)
        return AnswerQuery(self.embedding_provider, self.vector_store, self.llm_provider, budget)


def build_container(settings: Settings) -> Container:
    engine = create_engine(settings.database_url)
    session_factory = create_session_factory(engine)
    http_client = httpx.AsyncClient(headers={"User-Agent": _USER_AGENT}, follow_redirects=True)

    delivery_channel: DeliveryChannel
    if settings.enable_telegram_delivery:
        delivery_channel = TelegramDeliveryChannel(
            http_client, settings.telegram_bot_token, settings.telegram_chat_id
        )
    else:
        delivery_channel = NoopDeliveryChannel()

    return Container(
        settings=settings,
        engine=engine,
        session_factory=session_factory,
        http_client=http_client,
        paper_repository=SqlAlchemyPaperRepository(session_factory),
        digest_repository=SqlAlchemyDigestRepository(session_factory),
        vector_store=PgVectorStore(session_factory),
        embedding_provider=FastEmbedProvider(settings.embedding_model_name),
        llm_provider=AnthropicLLMProvider(
            settings.anthropic_api_key, settings.anthropic_model_cheap, settings.anthropic_model_capable
        ),
        delivery_channel=delivery_channel,
        topic_profile=settings.topic_profile(),
        query_rate_limiter=InMemoryRateLimiter(max_requests=settings.query_rate_limit_per_minute),
    )
