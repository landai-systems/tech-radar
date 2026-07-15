from datetime import date, datetime, timezone

import pytest

from longevity_radar.application.budget import TokenCostBudget
from longevity_radar.application.ports.llm import StructuredLLMResponse
from longevity_radar.application.use_cases.generate_digest import GenerateDigest
from longevity_radar.domain.entities import Paper
from longevity_radar.domain.value_objects import PaperId, Source


def _paper(external_id: str, title: str) -> Paper:
    return Paper(
        id=PaperId(Source.PUBMED, external_id),
        title=title,
        abstract="abstract",
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://example.com",
    )


class FakeLLM:
    def __init__(self, data: dict | None) -> None:
        self.data = data

    async def complete_structured(self, *, system, prompt, tier, schema, max_tokens=1024, cache_system_prompt=False):
        return StructuredLLMResponse(data=self.data, input_tokens=10, output_tokens=10, cost_usd=0.002)


@pytest.mark.asyncio
async def test_generate_digest_maps_structured_themes() -> None:
    papers = [_paper("1", "Paper A"), _paper("2", "Paper B")]
    data = {"themes": [{"title": "Theme 1", "summary": "Summary", "paper_indices": [0, 1], "hype_flags": []}]}
    use_case = GenerateDigest(FakeLLM(data), TokenCostBudget(10))

    digest = await use_case.run(date(2026, 1, 1), papers, {})

    assert len(digest.themes) == 1
    assert digest.themes[0].title == "Theme 1"
    assert len(digest.themes[0].paper_ids) == 2


@pytest.mark.asyncio
async def test_generate_digest_falls_back_when_tool_use_missing() -> None:
    papers = [_paper("1", "Paper A")]
    use_case = GenerateDigest(FakeLLM(None), TokenCostBudget(10))

    digest = await use_case.run(date(2026, 1, 1), papers, {})

    assert len(digest.themes) == 1
    assert "Synthesis unavailable" in digest.themes[0].summary


@pytest.mark.asyncio
async def test_generate_digest_empty_papers_short_circuits_without_llm_call() -> None:
    use_case = GenerateDigest(FakeLLM(None), TokenCostBudget(10))

    digest = await use_case.run(date(2026, 1, 1), [], {})

    assert digest.themes == []
