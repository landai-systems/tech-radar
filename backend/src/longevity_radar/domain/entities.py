from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum

from longevity_radar.domain.value_objects import PaperId, Source

__all__ = [
    "Source",
    "StudyDesign",
    "ModelSystem",
    "PeerReviewStatus",
    "HypeRisk",
    "Author",
    "Paper",
    "TopicProfile",
    "RelevanceAssessment",
    "CriticalAppraisal",
    "DigestTheme",
    "Digest",
]


class StudyDesign(StrEnum):
    RCT = "rct"
    COHORT = "cohort"
    CASE_CONTROL = "case_control"
    IN_VITRO = "in_vitro"
    ANIMAL_MODEL = "animal_model"
    REVIEW = "review"
    META_ANALYSIS = "meta_analysis"
    OBSERVATIONAL = "observational"
    UNKNOWN = "unknown"


class ModelSystem(StrEnum):
    IN_VITRO = "in_vitro"
    ANIMAL = "animal"
    HUMAN = "human"
    COMPUTATIONAL = "computational"
    UNKNOWN = "unknown"


class PeerReviewStatus(StrEnum):
    PREPRINT = "preprint"
    PEER_REVIEWED = "peer_reviewed"
    UNKNOWN = "unknown"


class HypeRisk(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True, slots=True)
class Author:
    name: str
    affiliation: str | None = None


@dataclass(slots=True)
class Paper:
    id: PaperId
    title: str
    abstract: str
    authors: list[Author]
    published_at: datetime
    url: str
    doi: str | None = None
    raw_categories: list[str] = field(default_factory=list)
    full_text: str | None = None

    @property
    def source(self) -> Source:
        return self.id.source

    def normalized_title(self) -> str:
        return " ".join(self.title.lower().split())


@dataclass(slots=True)
class TopicProfile:
    """Configurable interest profile -- single vertical (aging/longevity) for MVP."""

    keywords: list[str]

    def is_empty(self) -> bool:
        return len(self.keywords) == 0


@dataclass(slots=True)
class RelevanceAssessment:
    paper_id: PaperId
    is_relevant: bool
    confidence: float
    matched_keywords: list[str]
    reasoning: str | None = None


@dataclass(slots=True)
class CriticalAppraisal:
    paper_id: PaperId
    study_design: StudyDesign
    model_system: ModelSystem
    peer_review_status: PeerReviewStatus
    hype_risk: HypeRisk
    sample_size: int | None = None
    conflicts_of_interest: str | None = None
    notes: str = ""


@dataclass(slots=True)
class DigestTheme:
    title: str
    summary: str
    paper_ids: list[PaperId]
    hype_flags: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Digest:
    digest_date: date
    themes: list[DigestTheme]
    markdown: str
    generated_at: datetime
