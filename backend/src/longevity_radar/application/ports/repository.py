from __future__ import annotations

from datetime import date, datetime
from typing import Protocol

from longevity_radar.domain.entities import Digest, Paper
from longevity_radar.domain.value_objects import PaperId, Source


class PaperRepository(Protocol):
    async def get_known_ids(self, source: Source) -> set[str]:
        """External IDs already persisted for this source -- used to skip
        re-fetching/re-processing on repeated ingestion runs."""
        ...

    async def save_papers(self, papers: list[Paper]) -> None: ...

    async def get_by_ids(self, paper_ids: list[PaperId]) -> list[Paper]: ...

    async def list_recent(self, since: datetime) -> list[Paper]: ...


class DigestRepository(Protocol):
    async def save(self, digest: Digest) -> None: ...

    async def get_latest(self) -> Digest | None: ...

    async def get_by_date(self, digest_date: date) -> Digest | None: ...

    async def list_all(self, limit: int) -> list[Digest]: ...
