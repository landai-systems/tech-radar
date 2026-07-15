import pytest

from tech_radar.application.budget import TokenCostBudget
from tech_radar.application.ports.llm import LLMResponse
from tech_radar.application.ports.vector_store import VectorSearchResult
from tech_radar.application.use_cases.answer_query import AnswerQuery
from tech_radar.domain.value_objects import PaperId, Source


class FakeEmbeddings:
    dimension = 3

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return [[0.1, 0.2, 0.3] for _ in texts]


class FakeVectorStore:
    def __init__(self, results: list[VectorSearchResult]) -> None:
        self._results = results

    async def upsert(self, paper_id, embedding, text, metadata) -> None:
        raise NotImplementedError

    async def similarity_search(self, query_embedding, top_k):
        return self._results[:top_k]


class FakeLLM:
    async def complete(self, *, system, prompt, tier, max_tokens=1024, cache_system_prompt=False):
        return LLMResponse(text="Here is the answer.", input_tokens=5, output_tokens=5, cost_usd=0.0002)


@pytest.mark.asyncio
async def test_answer_query_with_no_indexed_papers_short_circuits() -> None:
    use_case = AnswerQuery(FakeEmbeddings(), FakeVectorStore([]), FakeLLM(), TokenCostBudget(10))

    result = await use_case.run("What improved qubit error rates?")

    assert "No indexed papers" in result.answer
    assert result.sources == []


@pytest.mark.asyncio
async def test_answer_query_returns_answer_and_sources() -> None:
    source = VectorSearchResult(
        paper_id=PaperId(Source.ARXIV, "1"), text="Surface-code error correction excerpt", score=0.9, metadata={"title": "T"}
    )
    use_case = AnswerQuery(FakeEmbeddings(), FakeVectorStore([source]), FakeLLM(), TokenCostBudget(10))

    result = await use_case.run("What improved qubit error rates?")

    assert result.answer == "Here is the answer."
    assert len(result.sources) == 1
    assert result.sources[0].paper_id == PaperId(Source.ARXIV, "1")
