from __future__ import annotations

import structlog
from fastapi import APIRouter, BackgroundTasks, Depends

from longevity_radar.interface.api.dependencies import get_container, require_api_key
from longevity_radar.interface.api.schemas import IngestionRunResponse
from longevity_radar.interface.composition_root import Container

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/ingestion", tags=["ingestion"])


async def _run_pipeline(container: Container) -> None:
    try:
        await container.build_daily_pipeline().run()
    except Exception:
        logger.exception("manual_ingestion_run_failed")


@router.post("/run", response_model=IngestionRunResponse, dependencies=[Depends(require_api_key)])
async def trigger_ingestion(
    background_tasks: BackgroundTasks, container: Container = Depends(get_container)
) -> IngestionRunResponse:
    background_tasks.add_task(_run_pipeline, container)
    return IngestionRunResponse(triggered=True, message="Daily pipeline started in the background.")
