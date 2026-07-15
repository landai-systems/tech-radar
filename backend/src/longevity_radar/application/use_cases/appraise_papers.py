from __future__ import annotations

from enum import Enum
from typing import TypeVar

import structlog

from longevity_radar.application.budget import TokenCostBudget
from longevity_radar.application.ports.llm import LLMProvider, ModelTier
from longevity_radar.domain.entities import (
    CriticalAppraisal,
    HypeRisk,
    ModelSystem,
    Paper,
    PeerReviewStatus,
    StudyDesign,
)

logger = structlog.get_logger(__name__)

_APPRAISAL_SYSTEM_PROMPT = """You are a rigorous scientific reviewer for an aging/longevity \
research digest. Your sole job is critical appraisal, never hype amplification. Given a \
paper's title and abstract, call the tool with your assessment. For `notes`, write one \
sentence on what would need to be true for this result to translate to human longevity \
outcomes, explicitly noting any mismatch between the model system and any human-relevance \
claims in the abstract."""

_APPRAISAL_SCHEMA = {
    "type": "object",
    "properties": {
        "study_design": {
            "type": "string",
            "enum": [
                "rct", "cohort", "case_control", "in_vitro", "animal_model",
                "review", "meta_analysis", "observational", "unknown",
            ],
        },
        "model_system": {
            "type": "string",
            "enum": ["in_vitro", "animal", "human", "computational", "unknown"],
        },
        "peer_review_status": {
            "type": "string",
            "enum": ["preprint", "peer_reviewed", "unknown"],
        },
        "sample_size": {"type": ["integer", "null"]},
        "conflicts_of_interest": {"type": ["string", "null"]},
        "hype_risk": {"type": "string", "enum": ["low", "medium", "high"]},
        "notes": {"type": "string"},
    },
    "required": ["study_design", "model_system", "peer_review_status", "hype_risk", "notes"],
}


_E = TypeVar("_E", bound=Enum)


def _safe_enum(enum_cls: type[_E], value: str, default: _E) -> _E:
    try:
        return enum_cls(value)
    except ValueError:
        return default


class AppraiseStudies:
    """Uses the capable LLM tier -- appraisal quality is the product's core
    differentiator, not a place to cut cost with the cheap tier."""

    def __init__(self, llm: LLMProvider, budget: TokenCostBudget) -> None:
        self._llm = llm
        self._budget = budget

    async def run(self, papers: list[Paper]) -> list[CriticalAppraisal]:
        appraisals: list[CriticalAppraisal] = []
        for paper in papers:
            appraisals.append(await self._appraise_one(paper))
        return appraisals

    async def _appraise_one(self, paper: Paper) -> CriticalAppraisal:
        prompt = f"Title: {paper.title}\n\nAbstract: {paper.abstract}"
        response = await self._llm.complete_structured(
            system=_APPRAISAL_SYSTEM_PROMPT,
            prompt=prompt,
            tier=ModelTier.CAPABLE,
            schema=_APPRAISAL_SCHEMA,
            max_tokens=500,
            cache_system_prompt=True,
        )
        self._budget.record(response.cost_usd)

        data = response.data
        if data is None:
            logger.warning("appraisal_missing_tool_use", paper_id=str(paper.id))
            data = {}

        return CriticalAppraisal(
            paper_id=paper.id,
            study_design=_safe_enum(StudyDesign, data.get("study_design", ""), StudyDesign.UNKNOWN),
            model_system=_safe_enum(ModelSystem, data.get("model_system", ""), ModelSystem.UNKNOWN),
            peer_review_status=_safe_enum(
                PeerReviewStatus, data.get("peer_review_status", ""), PeerReviewStatus.UNKNOWN
            ),
            hype_risk=_safe_enum(HypeRisk, data.get("hype_risk", ""), HypeRisk.MEDIUM),
            sample_size=data.get("sample_size"),
            conflicts_of_interest=data.get("conflicts_of_interest"),
            notes=data.get("notes", ""),
        )
