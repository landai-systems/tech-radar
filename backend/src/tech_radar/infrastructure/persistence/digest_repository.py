from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import async_sessionmaker

from tech_radar.domain.entities import Digest, DigestTheme
from tech_radar.domain.value_objects import PaperId, Source, TechDomain
from tech_radar.infrastructure.persistence.models import DigestModel


def _theme_to_dict(theme: DigestTheme) -> dict:
    return {
        "title": theme.title,
        "domain": theme.domain.value,
        "summary": theme.summary,
        "paper_ids": [str(pid) for pid in theme.paper_ids],
        "hype_flags": theme.hype_flags,
    }


def _theme_from_dict(data: dict) -> DigestTheme:
    paper_ids = []
    for raw in data.get("paper_ids", []):
        source_str, _, external_id = raw.partition(":")
        paper_ids.append(PaperId(Source(source_str), external_id))
    try:
        domain = TechDomain(data.get("domain", ""))
    except ValueError:
        domain = TechDomain.AI
    return DigestTheme(
        title=data["title"],
        summary=data["summary"],
        paper_ids=paper_ids,
        domain=domain,
        hype_flags=data.get("hype_flags", []),
    )


def _to_entity(row: DigestModel) -> Digest:
    return Digest(
        digest_date=row.digest_date,
        themes=[_theme_from_dict(t) for t in row.themes_json],
        markdown=row.markdown,
        generated_at=row.generated_at,
    )


class SqlAlchemyDigestRepository:
    def __init__(self, session_factory: async_sessionmaker) -> None:
        self._session_factory = session_factory

    async def save(self, digest: Digest) -> None:
        async with self._session_factory() as session:
            stmt = (
                pg_insert(DigestModel)
                .values(
                    digest_date=digest.digest_date,
                    markdown=digest.markdown,
                    themes_json=[_theme_to_dict(t) for t in digest.themes],
                    generated_at=digest.generated_at,
                )
                .on_conflict_do_update(
                    index_elements=["digest_date"],
                    set_={
                        "markdown": digest.markdown,
                        "themes_json": [_theme_to_dict(t) for t in digest.themes],
                        "generated_at": digest.generated_at,
                    },
                )
            )
            await session.execute(stmt)
            await session.commit()

    async def get_latest(self) -> Digest | None:
        async with self._session_factory() as session:
            result = await session.execute(
                select(DigestModel).order_by(DigestModel.digest_date.desc()).limit(1)
            )
            row = result.scalars().first()
            return _to_entity(row) if row else None

    async def get_by_date(self, digest_date: date) -> Digest | None:
        async with self._session_factory() as session:
            result = await session.execute(
                select(DigestModel).where(DigestModel.digest_date == digest_date)
            )
            row = result.scalars().first()
            return _to_entity(row) if row else None

    async def list_all(self, limit: int) -> list[Digest]:
        async with self._session_factory() as session:
            result = await session.execute(
                select(DigestModel).order_by(DigestModel.digest_date.desc()).limit(limit)
            )
            return [_to_entity(row) for row in result.scalars().all()]
