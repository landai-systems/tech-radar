from datetime import datetime, timezone

import pytest

from longevity_radar.application.budget import TokenCostBudget
from longevity_radar.application.ports.llm import LLMResponse
from longevity_radar.application.use_cases.filter_relevant_papers import FilterRelevantPapers
from longevity_radar.domain.entities import Paper, TopicProfile
from longevity_radar.domain.value_objects import PaperId, Source


def _paper(title: str, abstract: str) -> Paper:
    return Paper(
        id=PaperId(Source.ARXIV, "1"),
        title=title,
        abstract=abstract,
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://example.com",
    )


class FakeLLM:
    def __init__(self, reply: str) -> None:
        self.reply = reply
        self.calls = 0

    async def complete(self, *, system, prompt, tier, max_tokens=1024, cache_system_prompt=False):
        self.calls += 1
        return LLMResponse(text=self.reply, input_tokens=10, output_tokens=1, cost_usd=0.0001)


@pytest.mark.asyncio
async def test_zero_keyword_hits_never_calls_llm() -> None:
    paper = _paper("Unrelated topic", "Nothing relevant here")
    llm = FakeLLM("RELEVANT")
    budget = TokenCostBudget(limit_usd=10)
    use_case = FilterRelevantPapers(TopicProfile(keywords=["aging"]), llm, budget)

    assessments = await use_case.run([paper])

    assert assessments[0].is_relevant is False
    assert llm.calls == 0


@pytest.mark.asyncio
async def test_multiple_keyword_hits_skips_llm() -> None:
    paper = _paper("Aging and senescence", "Discusses aging and senescence together")
    llm = FakeLLM("RELEVANT")
    budget = TokenCostBudget(limit_usd=10)
    use_case = FilterRelevantPapers(TopicProfile(keywords=["aging", "senescence"]), llm, budget)

    assessments = await use_case.run([paper])

    assert assessments[0].is_relevant is True
    assert llm.calls == 0


@pytest.mark.asyncio
async def test_single_keyword_hit_is_borderline_and_calls_llm() -> None:
    paper = _paper("A study on aging", "Aging is mentioned once, otherwise about cooking")
    llm = FakeLLM("NOT_RELEVANT")
    budget = TokenCostBudget(limit_usd=10)
    use_case = FilterRelevantPapers(TopicProfile(keywords=["aging", "senescence"]), llm, budget)

    assessments = await use_case.run([paper])

    assert llm.calls == 1
    assert assessments[0].is_relevant is False
