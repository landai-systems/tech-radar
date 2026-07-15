from __future__ import annotations

from dataclasses import dataclass

import structlog

from tech_radar.application.budget import TokenCostBudget
from tech_radar.application.ports.embedding import EmbeddingProvider
from tech_radar.application.ports.llm import LLMProvider, ModelTier
from tech_radar.application.ports.vector_store import VectorSearchResult, VectorStore

logger = structlog.get_logger(__name__)

_QUERY_SYSTEM_PROMPT = """You are a research assistant answering questions against a corpus \
of AI, nuclear fusion, robotics, and quantum computing papers for a technically literate \
reader. Answer ONLY from the provided excerpts; if they don't contain the answer, say so \
plainly instead of guessing. Be concise and keep your critical-appraisal habit: flag \
reproducibility (is code/data available?) and preprint-vs-peer-reviewed status when relevant \
to your answer."""


@dataclass(frozen=True, slots=True)
class AnswerResult:
    answer: str
    sources: list[VectorSearchResult]


class AnswerQuery:
    def __init__(
        self,
        embeddings: EmbeddingProvider,
        vector_store: VectorStore,
        llm: LLMProvider,
        budget: TokenCostBudget,
        top_k: int = 8,
    ) -> None:
        self._embeddings = embeddings
        self._vector_store = vector_store
        self._llm = llm
        self._budget = budget
        self._top_k = top_k

    async def run(self, question: str) -> AnswerResult:
        [query_vector] = await self._embeddings.embed([question])
        sources = await self._vector_store.similarity_search(query_vector, top_k=self._top_k)

        if not sources:
            return AnswerResult(answer="No indexed papers match this question yet.", sources=[])

        context = "\n\n---\n\n".join(f"Source [{i}]: {s.text}" for i, s in enumerate(sources))
        prompt = f"Question: {question}\n\nExcerpts:\n{context}"

        response = await self._llm.complete(
            system=_QUERY_SYSTEM_PROMPT,
            prompt=prompt,
            tier=ModelTier.CAPABLE,
            max_tokens=800,
        )
        self._budget.record(response.cost_usd)
        return AnswerResult(answer=response.text.strip(), sources=sources)
