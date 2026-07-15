from __future__ import annotations

import structlog

from longevity_radar.application.budget import TokenCostBudget
from longevity_radar.application.ports.llm import LLMProvider, ModelTier
from longevity_radar.domain.entities import Paper, RelevanceAssessment, TopicProfile
from longevity_radar.domain.services.relevance import is_borderline, keyword_match

logger = structlog.get_logger(__name__)

_BORDERLINE_SYSTEM_PROMPT = (
    "You are a strict relevance classifier for an aging/longevity research "
    "digest. Given a paper title and abstract, answer with exactly one word: "
    "RELEVANT or NOT_RELEVANT. A paper is RELEVANT only if its primary "
    "subject is aging biology, longevity interventions, or a named topic in "
    "the profile -- not merely a passing mention."
)


class FilterRelevantPapers:
    """Keyword pass first (free, deterministic); only single-keyword
    'borderline' hits are escalated to the cheap LLM tier, keeping the
    common cases (0 hits -> drop, 2+ hits -> keep) free of LLM cost."""

    def __init__(self, profile: TopicProfile, llm: LLMProvider, budget: TokenCostBudget) -> None:
        self._profile = profile
        self._llm = llm
        self._budget = budget

    async def run(self, papers: list[Paper]) -> list[RelevanceAssessment]:
        assessments: list[RelevanceAssessment] = []
        for paper in papers:
            matched = keyword_match(paper, self._profile)
            if not matched:
                assessments.append(
                    RelevanceAssessment(paper.id, is_relevant=False, confidence=1.0, matched_keywords=[])
                )
                continue

            if not is_borderline(matched):
                assessments.append(
                    RelevanceAssessment(paper.id, is_relevant=True, confidence=1.0, matched_keywords=matched)
                )
                continue

            assessments.append(await self._classify_borderline(paper, matched))

        return assessments

    async def _classify_borderline(self, paper: Paper, matched: list[str]) -> RelevanceAssessment:
        prompt = f"Title: {paper.title}\n\nAbstract: {paper.abstract}"
        response = await self._llm.complete(
            system=_BORDERLINE_SYSTEM_PROMPT,
            prompt=prompt,
            tier=ModelTier.CHEAP,
            max_tokens=8,
            cache_system_prompt=True,
        )
        self._budget.record(response.cost_usd)
        is_relevant = "NOT_RELEVANT" not in response.text.upper() and "RELEVANT" in response.text.upper()
        return RelevanceAssessment(
            paper.id,
            is_relevant=is_relevant,
            confidence=0.6,
            matched_keywords=matched,
            reasoning=response.text.strip(),
        )
