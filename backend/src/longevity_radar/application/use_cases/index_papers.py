from __future__ import annotations

import structlog

from longevity_radar.application.ports.embedding import EmbeddingProvider
from longevity_radar.application.ports.vector_store import VectorStore
from longevity_radar.domain.entities import Paper

logger = structlog.get_logger(__name__)


class IndexPapers:
    """Embeds title+abstract (full text is out of scope for MVP, see ADR
    §5) and upserts into the vector store for later RAG retrieval."""

    def __init__(self, embeddings: EmbeddingProvider, vector_store: VectorStore) -> None:
        self._embeddings = embeddings
        self._vector_store = vector_store

    async def run(self, papers: list[Paper]) -> None:
        if not papers:
            return
        texts = [f"{p.title}\n\n{p.abstract}" for p in papers]
        vectors = await self._embeddings.embed(texts)
        for paper, text, vector in zip(papers, texts, vectors, strict=True):
            await self._vector_store.upsert(
                paper.id,
                vector,
                text,
                metadata={"title": paper.title, "url": paper.url, "source": str(paper.source)},
            )
        logger.info("indexing_done", count=len(papers))
