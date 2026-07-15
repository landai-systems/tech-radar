from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum

from tech_radar.domain.value_objects import PaperId, Source, TechDomain

__all__ = [
    "Source",
    "TechDomain",
    "EvidenceType",
    "ResearchOrigin",
    "ReproducibilityStatus",
    "PeerReviewStatus",
    "HypeRisk",
    "Author",
    "Paper",
    "DomainKeywordProfile",
    "TopicProfile",
    "RelevanceAssessment",
    "CriticalAppraisal",
    "DigestTheme",
    "Digest",
]


class EvidenceType(StrEnum):
    """What kind of result the paper actually reports -- the tech-research
    analogue of biomedical "study design"."""

    BENCHMARK_RESULT = "benchmark_result"
    EXPERIMENTAL_DEMONSTRATION = "experimental_demonstration"
    SIMULATION = "simulation"
    THEORETICAL = "theoretical"
    SURVEY_REVIEW = "survey_review"
    PRESS_RELEASE = "press_release"
    UNKNOWN = "unknown"


class ResearchOrigin(StrEnum):
    """Who produced the result -- relevant because industry press releases
    and academic preprints warrant different amounts of skepticism."""

    ACADEMIC = "academic"
    INDUSTRY_LAB = "industry_lab"
    INDUSTRY_PRODUCT_TEAM = "industry_product_team"
    COLLABORATION = "collaboration"
    UNKNOWN = "unknown"


class ReproducibilityStatus(StrEnum):
    CODE_AND_DATA_AVAILABLE = "code_and_data_available"
    CODE_AVAILABLE = "code_available"
    PROMISED = "promised"
    NOT_AVAILABLE = "not_available"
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
class DomainKeywordProfile:
    domain: TechDomain
    keywords: list[str]


@dataclass(slots=True)
class TopicProfile:
    """Configurable interest profile: one keyword list per watched tech
    domain (AI, nuclear fusion, robotics, quantum computing)."""

    domain_profiles: list[DomainKeywordProfile]

    def is_empty(self) -> bool:
        return all(len(p.keywords) == 0 for p in self.domain_profiles)

    def keywords_for(self, domain: TechDomain) -> list[str]:
        for profile in self.domain_profiles:
            if profile.domain == domain:
                return profile.keywords
        return []


@dataclass(slots=True)
class RelevanceAssessment:
    paper_id: PaperId
    is_relevant: bool
    confidence: float
    matched_keywords: list[str]
    matched_domains: list[TechDomain] = field(default_factory=list)
    reasoning: str | None = None


@dataclass(slots=True)
class CriticalAppraisal:
    paper_id: PaperId
    evidence_type: EvidenceType
    research_origin: ResearchOrigin
    reproducibility: ReproducibilityStatus
    peer_review_status: PeerReviewStatus
    hype_risk: HypeRisk
    scale_or_hardware_claim: str | None = None
    conflicts_of_interest: str | None = None
    notes: str = ""


@dataclass(slots=True)
class DigestTheme:
    title: str
    summary: str
    paper_ids: list[PaperId]
    domain: TechDomain = TechDomain.AI
    hype_flags: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Digest:
    digest_date: date
    themes: list[DigestTheme]
    markdown: str
    generated_at: datetime
