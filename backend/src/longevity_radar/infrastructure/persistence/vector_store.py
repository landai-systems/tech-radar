from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import async_sessionmaker

from longevity_radar.application.ports.vector_store import VectorSearchResult
from longevity_radar.domain.value_objects import PaperId, Source
from longevity_radar.infrastructure.persistence.models import PaperEmbeddingModel


class PgVectorStore:
    def __init__(self, session_factory: async_sessionmaker) -> None:
        self._session_factory = session_factory

    async def upsert(self, paper_id: PaperId, embedding: list[float], text: str, metadata: dict) -> None:
        async with self._session_factory() as session:
            stmt = (
                pg_insert(PaperEmbeddingModel)
                .values(
                    paper_source=str(paper_id.source),
                    paper_external_id=paper_id.external_id,
                    text=text,
                    embedding=embedding,
                    meta=metadata,
                )
                .on_conflict_do_update(
                    constraint="uq_embeddings_paper",
                    set_={"text": text, "embedding": embedding, "meta": metadata},
                )
            )
            await session.execute(stmt)
            await session.commit()

    async def similarity_search(self, query_embedding: list[float], top_k: int) -> list[VectorSearchResult]:
        async with self._session_factory() as session:
            distance = PaperEmbeddingModel.embedding.cosine_distance(query_embedding)
            result = await session.execute(
                select(PaperEmbeddingModel, distance.label("distance"))
                .order_by(distance)
                .limit(top_k)
            )
            search_results = []
            for row, distance_value in result.all():
                search_results.append(
                    VectorSearchResult(
                        paper_id=PaperId(Source(row.paper_source), row.paper_external_id),
                        text=row.text,
                        score=1.0 - float(distance_value),
                        metadata=row.meta,
                    )
                )
            return search_results
