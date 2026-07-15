from __future__ import annotations

from fastapi import APIRouter

from tech_radar.interface.api.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse()
