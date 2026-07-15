from datetime import datetime, timezone

import pytest

from tech_radar.application.budget import TokenCostBudget
from tech_radar.application.ports.llm import LLMResponse
from tech_radar.application.use_cases.filter_relevant_papers import FilterRelevantPapers
from tech_radar.domain.entities import DomainKeywordProfile, Paper, TopicProfile
from tech_radar.domain.value_objects import PaperId, Source, TechDomain


def _paper(title: str, abstract: str) -> Paper:
    return Paper(
        id=PaperId(Source.ARXIV, "1"),
        title=title,
        abstract=abstract,
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://example.com",
    )


def _profile(keywords: list[str], domain: TechDomain = TechDomain.AI) -> TopicProfile:
    return TopicProfile(domain_profiles=[DomainKeywordProfile(domain=domain, keywords=keywords)])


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
    use_case = FilterRelevantPapers(_profile(["transformer"]), llm, budget)

    assessments = await use_case.run([paper])

    assert assessments[0].is_relevant is False
    assert llm.calls == 0


@pytest.mark.asyncio
async def test_multiple_keyword_hits_skips_llm_and_records_domain() -> None:
    paper = _paper("Transformer scaling laws", "Discusses transformer and scaling law together")
    llm = FakeLLM("RELEVANT")
    budget = TokenCostBudget(limit_usd=10)
    use_case = FilterRelevantPapers(_profile(["transformer", "scaling law"]), llm, budget)

    assessments = await use_case.run([paper])

    assert assessments[0].is_relevant is True
    assert assessments[0].matched_domains == [TechDomain.AI]
    assert llm.calls == 0


@pytest.mark.asyncio
async def test_single_keyword_hit_is_borderline_and_calls_llm() -> None:
    paper = _paper("A study on transformers", "Transformer is mentioned once, otherwise about cooking")
    llm = FakeLLM("NOT_RELEVANT")
    budget = TokenCostBudget(limit_usd=10)
    use_case = FilterRelevantPapers(_profile(["transformer", "scaling law"]), llm, budget)

    assessments = await use_case.run([paper])

    assert llm.calls == 1
    assert assessments[0].is_relevant is False


@pytest.mark.asyncio
async def test_hits_split_across_two_domains_are_not_borderline() -> None:
    paper = _paper(
        "Reinforcement learning for robot arms",
        "We combine reinforcement learning with robot arm control.",
    )
    llm = FakeLLM("RELEVANT")
    budget = TokenCostBudget(limit_usd=10)
    profile = TopicProfile(
        domain_profiles=[
            DomainKeywordProfile(domain=TechDomain.AI, keywords=["reinforcement learning"]),
            DomainKeywordProfile(domain=TechDomain.ROBOTICS, keywords=["robot arm"]),
        ]
    )
    use_case = FilterRelevantPapers(profile, llm, budget)

    assessments = await use_case.run([paper])

    assert llm.calls == 0
    assert assessments[0].is_relevant is True
    assert set(assessments[0].matched_domains) == {TechDomain.AI, TechDomain.ROBOTICS}
