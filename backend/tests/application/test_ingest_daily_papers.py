from datetime import datetime, timezone

import pytest

from longevity_radar.application.use_cases.ingest_daily_papers import IngestDailyPapers
from longevity_radar.domain.entities import Paper
from longevity_radar.domain.value_objects import PaperId, Source


def _paper(source: Source, external_id: str, title: str = "Title") -> Paper:
    return Paper(
        id=PaperId(source, external_id),
        title=title,
        abstract="abstract",
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://example.com",
    )


class FakeSource:
    def __init__(self, source: Source, papers: list[Paper], raise_error: bool = False) -> None:
        self.source = source
        self._papers = papers
        self._raise_error = raise_error

    async def fetch_since(self, since: datetime) -> list[Paper]:
        if self._raise_error:
            raise RuntimeError("source unavailable")
        return self._papers


class FakeRepository:
    def __init__(self, known_ids: set[str] | None = None) -> None:
        self.known_ids = known_ids or set()
        self.saved: list[Paper] = []

    async def get_known_ids(self, source: Source) -> set[str]:
        return self.known_ids

    async def save_papers(self, papers: list[Paper]) -> None:
        self.saved.extend(papers)

    async def get_by_ids(self, paper_ids):
        return []

    async def list_recent(self, since: datetime):
        return []


@pytest.mark.asyncio
async def test_ingest_skips_known_ids() -> None:
    source = FakeSource(Source.ARXIV, [_paper(Source.ARXIV, "1"), _paper(Source.ARXIV, "2")])
    repo = FakeRepository(known_ids={"1"})

    use_case = IngestDailyPapers([source], repo)
    result = await use_case.run(datetime(2026, 1, 1, tzinfo=timezone.utc))

    assert [p.id.external_id for p in result] == ["2"]
    assert len(repo.saved) == 1


@pytest.mark.asyncio
async def test_ingest_continues_when_one_source_fails() -> None:
    healthy = FakeSource(Source.ARXIV, [_paper(Source.ARXIV, "1")])
    broken = FakeSource(Source.PUBMED, [], raise_error=True)
    repo = FakeRepository()

    use_case = IngestDailyPapers([healthy, broken], repo)
    result = await use_case.run(datetime(2026, 1, 1, tzinfo=timezone.utc))

    assert len(result) == 1


@pytest.mark.asyncio
async def test_ingest_dedupes_across_sources() -> None:
    a = _paper(Source.BIORXIV, "bx1", "Same Title")
    b = _paper(Source.PUBMED, "pm1", "Same Title")
    source_a = FakeSource(Source.BIORXIV, [a])
    source_b = FakeSource(Source.PUBMED, [b])
    repo = FakeRepository()

    use_case = IngestDailyPapers([source_a, source_b], repo)
    result = await use_case.run(datetime(2026, 1, 1, tzinfo=timezone.utc))

    assert len(result) == 1
