from datetime import datetime, timezone

from tech_radar.domain.entities import Paper
from tech_radar.domain.services.dedup import dedupe_papers
from tech_radar.domain.value_objects import PaperId, Source


def _paper(external_id: str, title: str, doi: str | None = None) -> Paper:
    return Paper(
        id=PaperId(Source.ARXIV, external_id),
        title=title,
        abstract="abstract",
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://example.com",
        doi=doi,
    )


def test_dedupe_keeps_all_when_no_overlap() -> None:
    papers = [_paper("1", "Title A"), _paper("2", "Title B")]
    assert len(dedupe_papers(papers)) == 2


def test_dedupe_by_doi_keeps_first_seen() -> None:
    first = _paper("2601.00001", "Same paper, v1", doi="10.1/xyz")
    second = _paper("2601.00001v2", "Same paper, v2", doi="10.1/xyz")

    result = dedupe_papers([first, second])

    assert len(result) == 1
    assert result[0].id.external_id == "2601.00001"


def test_dedupe_by_normalized_title_when_no_doi() -> None:
    a = _paper("1", "  Scaling   Laws  ")
    b = _paper("2", "scaling laws")

    result = dedupe_papers([a, b])

    assert len(result) == 1


def test_dedupe_collapses_same_paper_returned_by_overlapping_category_queries() -> None:
    """A single arXiv paper cross-listed under e.g. cs.AI and cs.LG can be
    returned once per queried category; ingestion must not double-count it."""
    a = _paper("2601.00042", "Efficient attention mechanisms")
    b = _paper("2601.00042", "Efficient attention mechanisms")

    result = dedupe_papers([a, b])

    assert len(result) == 1
