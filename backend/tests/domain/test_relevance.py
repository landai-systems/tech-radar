from datetime import datetime, timezone

from tech_radar.domain.entities import DomainKeywordProfile, Paper, TopicProfile
from tech_radar.domain.services.relevance import is_borderline, keyword_match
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


def _profile(**domain_keywords: list[str]) -> TopicProfile:
    return TopicProfile(
        domain_profiles=[
            DomainKeywordProfile(domain=TechDomain(name.lower()), keywords=kws)
            for name, kws in domain_keywords.items()
        ]
    )


def test_keyword_match_case_insensitive_within_domain() -> None:
    paper = _paper("Large language models", "We study transformer scaling laws.")
    profile = _profile(ai=["large language model", "transformer", "unrelated"])

    matched = keyword_match(paper, profile)

    assert set(matched[TechDomain.AI]) == {"large language model", "transformer"}


def test_keyword_match_no_hits_returns_empty_dict() -> None:
    paper = _paper("Tokamak plasma confinement", "Nothing about AI here.")
    profile = _profile(ai=["transformer", "reinforcement learning"])

    assert keyword_match(paper, profile) == {}


def test_keyword_match_spans_multiple_domains() -> None:
    paper = _paper(
        "Reinforcement learning for robotic manipulation",
        "We train a policy network to control a robot arm.",
    )
    profile = _profile(
        ai=["reinforcement learning"],
        robotics=["robotic manipulation", "robot arm"],
    )

    matched = keyword_match(paper, profile)

    assert matched[TechDomain.AI] == ["reinforcement learning"]
    assert set(matched[TechDomain.ROBOTICS]) == {"robotic manipulation", "robot arm"}


def test_is_borderline_single_total_match_only() -> None:
    assert is_borderline({TechDomain.AI: ["transformer"]}) is True
    assert is_borderline({}) is False
    assert is_borderline({TechDomain.AI: ["transformer", "llm"]}) is False
    assert (
        is_borderline({TechDomain.AI: ["transformer"], TechDomain.ROBOTICS: ["robot arm"]})
        is False
    )
