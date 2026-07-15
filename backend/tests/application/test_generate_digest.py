from datetime import date, datetime, timezone

import pytest

from tech_radar.application.budget import TokenCostBudget
from tech_radar.application.ports.llm import StructuredLLMResponse
from tech_radar.application.use_cases.generate_digest import GenerateDigest
from tech_radar.domain.entities import Paper
from tech_radar.domain.value_objects import PaperId, Source, TechDomain


def _paper(external_id: str, title: str) -> Paper:
    return Paper(
        id=PaperId(Source.ARXIV, external_id),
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
async def test_generate_digest_maps_structured_themes_with_domain() -> None:
    papers = [_paper("1", "Paper A"), _paper("2", "Paper B")]
    data = {
        "themes": [
            {
                "title": "Theme 1",
                "domain": "quantum_computing",
                "summary": "Summary",
                "paper_indices": [0, 1],
                "hype_flags": [],
            }
        ]
    }
    use_case = GenerateDigest(FakeLLM(data), TokenCostBudget(10))

    digest = await use_case.run(date(2026, 1, 1), papers, {})

    assert len(digest.themes) == 1
    assert digest.themes[0].title == "Theme 1"
    assert digest.themes[0].domain == TechDomain.QUANTUM_COMPUTING
    assert len(digest.themes[0].paper_ids) == 2


@pytest.mark.asyncio
async def test_generate_digest_defaults_to_ai_domain_on_invalid_value() -> None:
    papers = [_paper("1", "Paper A")]
    data = {"themes": [{"title": "T", "domain": "not-a-real-domain", "summary": "S", "paper_indices": [0]}]}
    use_case = GenerateDigest(FakeLLM(data), TokenCostBudget(10))

    digest = await use_case.run(date(2026, 1, 1), papers, {})

    assert digest.themes[0].domain == TechDomain.AI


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
