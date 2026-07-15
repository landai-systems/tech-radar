from datetime import datetime, timezone

from longevity_radar.domain.entities import Paper
from longevity_radar.domain.services.dedup import dedupe_papers
from longevity_radar.domain.value_objects import PaperId, Source


def _paper(source: Source, external_id: str, title: str, doi: str | None = None) -> Paper:
    return Paper(
        id=PaperId(source, external_id),
        title=title,
        abstract="abstract",
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://example.com",
        doi=doi,
    )


def test_dedupe_keeps_all_when_no_overlap() -> None:
    papers = [_paper(Source.ARXIV, "1", "Title A"), _paper(Source.PUBMED, "2", "Title B")]
    assert len(dedupe_papers(papers)) == 2


def test_dedupe_by_doi_prefers_peer_reviewed_source() -> None:
    preprint = _paper(Source.BIORXIV, "bx1", "Same paper", doi="10.1/xyz")
    published = _paper(Source.PUBMED, "pm1", "Same paper", doi="10.1/xyz")

    result = dedupe_papers([preprint, published])

    assert len(result) == 1
    assert result[0].source == Source.PUBMED


def test_dedupe_by_normalized_title_when_no_doi() -> None:
    a = _paper(Source.ARXIV, "1", "  Aging   Clocks  ")
    b = _paper(Source.BIORXIV, "2", "aging clocks")

    result = dedupe_papers([a, b])

    assert len(result) == 1
