from __future__ import annotations

from enum import Enum
from typing import TypeVar

import structlog

from tech_radar.application.budget import TokenCostBudget
from tech_radar.application.ports.llm import LLMProvider, ModelTier
from tech_radar.domain.entities import (
    CriticalAppraisal,
    EvidenceType,
    HypeRisk,
    Paper,
    PeerReviewStatus,
    ReproducibilityStatus,
    ResearchOrigin,
)

logger = structlog.get_logger(__name__)

_APPRAISAL_SYSTEM_PROMPT = """You are a rigorous technology reviewer for a digest that tracks \
real progress in AI, nuclear fusion, robotics, and quantum computing -- and separates it from \
hype. Your sole job is critical appraisal, never hype amplification. Given a paper's title and \
abstract, call the tool with your assessment. Judge reproducibility by whether code/data \
availability is claimed or evident, judge research_origin by the apparent affiliation of the \
authors, and use scale_or_hardware_claim to record any headline scale or hardware claim (e.g. \
"175B parameters", "10x qubit coherence time", "net energy gain") worth independent scrutiny -- \
leave it null if the paper makes no such claim. For `notes`, write one sentence on what would \
need to be true for this result to hold up, explicitly noting any mismatch between the \
evidence actually presented and the significance claimed in the abstract."""

_APPRAISAL_SCHEMA = {
    "type": "object",
    "properties": {
        "evidence_type": {
            "type": "string",
            "enum": [
                "benchmark_result", "experimental_demonstration", "simulation",
                "theoretical", "survey_review", "press_release", "unknown",
            ],
        },
        "research_origin": {
            "type": "string",
            "enum": ["academic", "industry_lab", "industry_product_team", "collaboration", "unknown"],
        },
        "reproducibility": {
            "type": "string",
            "enum": ["code_and_data_available", "code_available", "promised", "not_available", "unknown"],
        },
        "peer_review_status": {
            "type": "string",
            "enum": ["preprint", "peer_reviewed", "unknown"],
        },
        "scale_or_hardware_claim": {"type": ["string", "null"]},
        "conflicts_of_interest": {"type": ["string", "null"]},
        "hype_risk": {"type": "string", "enum": ["low", "medium", "high"]},
        "notes": {"type": "string"},
    },
    "required": ["evidence_type", "research_origin", "reproducibility", "peer_review_status", "hype_risk", "notes"],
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
            evidence_type=_safe_enum(EvidenceType, data.get("evidence_type", ""), EvidenceType.UNKNOWN),
            research_origin=_safe_enum(ResearchOrigin, data.get("research_origin", ""), ResearchOrigin.UNKNOWN),
            reproducibility=_safe_enum(
                ReproducibilityStatus, data.get("reproducibility", ""), ReproducibilityStatus.UNKNOWN
            ),
            peer_review_status=_safe_enum(
                PeerReviewStatus, data.get("peer_review_status", ""), PeerReviewStatus.UNKNOWN
            ),
            hype_risk=_safe_enum(HypeRisk, data.get("hype_risk", ""), HypeRisk.MEDIUM),
            scale_or_hardware_claim=data.get("scale_or_hardware_claim"),
            conflicts_of_interest=data.get("conflicts_of_interest"),
            notes=data.get("notes", ""),
        )
