from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import async_sessionmaker

from longevity_radar.domain.entities import Author, Paper
from longevity_radar.domain.value_objects import PaperId, Source
from longevity_radar.infrastructure.persistence.models import PaperModel


class SqlAlchemyPaperRepository:
    def __init__(self, session_factory: async_sessionmaker) -> None:
        self._session_factory = session_factory

    async def get_known_ids(self, source: Source) -> set[str]:
        async with self._session_factory() as session:
            result = await session.execute(
                select(PaperModel.external_id).where(PaperModel.source == str(source))
            )
            return {row[0] for row in result.all()}

    async def save_papers(self, papers: list[Paper]) -> None:
        if not papers:
            return
        async with self._session_factory() as session:
            for paper in papers:
                stmt = (
                    pg_insert(PaperModel)
                    .values(
                        source=str(paper.source),
                        external_id=paper.id.external_id,
                        title=paper.title,
                        abstract=paper.abstract,
                        authors=[{"name": a.name, "affiliation": a.affiliation} for a in paper.authors],
                        published_at=paper.published_at,
                        url=paper.url,
                        doi=paper.doi,
                        raw_categories=paper.raw_categories,
                        full_text=paper.full_text,
                    )
                    .on_conflict_do_nothing(constraint="uq_papers_source_external_id")
                )
                await session.execute(stmt)
            await session.commit()

    async def get_by_ids(self, paper_ids: list[PaperId]) -> list[Paper]:
        if not paper_ids:
            return []
        async with self._session_factory() as session:
            conditions = [
                (PaperModel.source == str(pid.source)) & (PaperModel.external_id == pid.external_id)
                for pid in paper_ids
            ]
            combined = conditions[0]
            for cond in conditions[1:]:
                combined = combined | cond
            result = await session.execute(select(PaperModel).where(combined))
            return [_to_entity(row) for row in result.scalars().all()]

    async def list_recent(self, since: datetime) -> list[Paper]:
        async with self._session_factory() as session:
            result = await session.execute(
                select(PaperModel).where(PaperModel.published_at >= since).order_by(PaperModel.published_at.desc())
            )
            return [_to_entity(row) for row in result.scalars().all()]


def _to_entity(row: PaperModel) -> Paper:
    return Paper(
        id=PaperId(Source(row.source), row.external_id),
        title=row.title,
        abstract=row.abstract,
        authors=[Author(name=a["name"], affiliation=a.get("affiliation")) for a in row.authors],
        published_at=row.published_at,
        url=row.url,
        doi=row.doi,
        raw_categories=row.raw_categories,
        full_text=row.full_text,
    )
