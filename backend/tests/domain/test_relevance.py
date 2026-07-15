from datetime import datetime, timezone

from longevity_radar.domain.entities import Paper, TopicProfile
from longevity_radar.domain.services.relevance import is_borderline, keyword_match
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


def test_keyword_match_case_insensitive() -> None:
    paper = _paper("Senescence in aging cells", "We study NAD+ metabolism.")
    profile = TopicProfile(keywords=["senescence", "nad+", "unrelated"])

    matched = keyword_match(paper, profile)

    assert set(matched) == {"senescence", "nad+"}


def test_keyword_match_no_hits() -> None:
    paper = _paper("Quantum computing advances", "Nothing biological here.")
    profile = TopicProfile(keywords=["aging", "senescence"])

    assert keyword_match(paper, profile) == []


def test_is_borderline_single_match_only() -> None:
    assert is_borderline(["aging"]) is True
    assert is_borderline([]) is False
    assert is_borderline(["aging", "senescence"]) is False
