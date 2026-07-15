from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status

from tech_radar.domain.services.digest_formatter import extract_preview, theme_domains
from tech_radar.interface.api.dependencies import get_container
from tech_radar.interface.api.schemas import DigestDetail, DigestSummary
from tech_radar.interface.composition_root import Container

router = APIRouter(prefix="/digests", tags=["digests"])


@router.get("", response_model=list[DigestSummary])
async def list_digests(limit: int = 30, container: Container = Depends(get_container)) -> list[DigestSummary]:
    digests = await container.digest_repository.list_all(limit)
    return [
        DigestSummary(
            digest_date=d.digest_date,
            theme_count=len(d.themes),
            generated_at=d.generated_at,
            preview=extract_preview(d.themes),
            domains=[domain.value for domain in theme_domains(d.themes)],
        )
        for d in digests
    ]


@router.get("/latest", response_model=DigestDetail)
async def get_latest_digest(container: Container = Depends(get_container)) -> DigestDetail:
    digest = await container.digest_repository.get_latest()
    if digest is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No digest available yet")
    return DigestDetail(
        digest_date=digest.digest_date,
        markdown=digest.markdown,
        generated_at=digest.generated_at,
        domains=[domain.value for domain in theme_domains(digest.themes)],
    )


@router.get("/{digest_date}", response_model=DigestDetail)
async def get_digest_by_date(digest_date: date, container: Container = Depends(get_container)) -> DigestDetail:
    digest = await container.digest_repository.get_by_date(digest_date)
    if digest is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No digest for this date")
    return DigestDetail(
        digest_date=digest.digest_date,
        markdown=digest.markdown,
        generated_at=digest.generated_at,
        domains=[domain.value for domain in theme_domains(digest.themes)],
    )
