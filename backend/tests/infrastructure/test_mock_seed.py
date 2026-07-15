import pytest

from tech_radar.domain.entities import Digest, Paper
from tech_radar.domain.value_objects import PaperId, TechDomain
from tech_radar.infrastructure.dev.mock_seed import seed_mock_data_if_enabled


class FakePaperRepository:
    def __init__(self) -> None:
        self.saved: list[Paper] = []

    async def get_known_ids(self, source):
        return set()

    async def save_papers(self, papers: list[Paper]) -> None:
        self.saved.extend(papers)

    async def get_by_ids(self, paper_ids: list[PaperId]):
        return []

    async def list_recent(self, since):
        return []


class FakeDigestRepository:
    def __init__(self, existing: Digest | None = None) -> None:
        self.existing = existing
        self.saved: list[Digest] = []

    async def save(self, digest: Digest) -> None:
        self.saved.append(digest)

    async def get_latest(self) -> Digest | None:
        return self.existing

    async def get_by_date(self, digest_date):
        return None

    async def list_all(self, limit: int):
        return []


@pytest.mark.asyncio
async def test_seed_does_nothing_when_disabled() -> None:
    papers = FakePaperRepository()
    digests = FakeDigestRepository()

    await seed_mock_data_if_enabled(enabled=False, paper_repository=papers, digest_repository=digests)

    assert papers.saved == []
    assert digests.saved == []


@pytest.mark.asyncio
async def test_seed_populates_when_enabled_and_empty() -> None:
    papers = FakePaperRepository()
    digests = FakeDigestRepository(existing=None)

    await seed_mock_data_if_enabled(enabled=True, paper_repository=papers, digest_repository=digests)

    assert len(papers.saved) > 0
    assert len(digests.saved) == 1
    assert len(digests.saved[0].themes) > 0
    seeded_domains = {theme.domain for theme in digests.saved[0].themes}
    assert seeded_domains == {
        TechDomain.AI,
        TechDomain.NUCLEAR_FUSION,
        TechDomain.ROBOTICS,
        TechDomain.QUANTUM_COMPUTING,
    }


@pytest.mark.asyncio
async def test_seed_skips_when_digest_already_exists() -> None:
    from datetime import UTC, date, datetime

    existing_digest = Digest(digest_date=date.today(), themes=[], markdown="", generated_at=datetime.now(UTC))
    papers = FakePaperRepository()
    digests = FakeDigestRepository(existing=existing_digest)

    await seed_mock_data_if_enabled(enabled=True, paper_repository=papers, digest_repository=digests)

    assert papers.saved == []
    assert digests.saved == []
