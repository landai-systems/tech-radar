from datetime import datetime, timezone

import pytest

from longevity_radar.application.budget import TokenCostBudget
from longevity_radar.application.ports.llm import StructuredLLMResponse
from longevity_radar.application.use_cases.appraise_papers import AppraiseStudies
from longevity_radar.domain.entities import HypeRisk, Paper, StudyDesign
from longevity_radar.domain.value_objects import PaperId, Source


def _paper() -> Paper:
    return Paper(
        id=PaperId(Source.PUBMED, "1"),
        title="Title",
        abstract="Abstract",
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://example.com",
    )


class FakeLLM:
    def __init__(self, data: dict | None) -> None:
        self.data = data

    async def complete_structured(self, *, system, prompt, tier, schema, max_tokens=1024, cache_system_prompt=False):
        return StructuredLLMResponse(data=self.data, input_tokens=10, output_tokens=10, cost_usd=0.001)


@pytest.mark.asyncio
async def test_appraise_maps_structured_response() -> None:
    data = {
        "study_design": "rct",
        "model_system": "human",
        "peer_review_status": "peer_reviewed",
        "sample_size": 50,
        "conflicts_of_interest": None,
        "hype_risk": "low",
        "notes": "ok",
    }
    use_case = AppraiseStudies(FakeLLM(data), TokenCostBudget(10))

    [appraisal] = await use_case.run([_paper()])

    assert appraisal.study_design == StudyDesign.RCT
    assert appraisal.sample_size == 50
    assert appraisal.hype_risk == HypeRisk.LOW


@pytest.mark.asyncio
async def test_appraise_falls_back_gracefully_when_tool_use_missing() -> None:
    use_case = AppraiseStudies(FakeLLM(None), TokenCostBudget(10))

    [appraisal] = await use_case.run([_paper()])

    assert appraisal.study_design == StudyDesign.UNKNOWN
    assert appraisal.hype_risk == HypeRisk.MEDIUM
