from __future__ import annotations

import structlog
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from longevity_radar.interface.composition_root import Container

logger = structlog.get_logger(__name__)


def build_scheduler(container: Container) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()

    async def job() -> None:
        logger.info("scheduled_daily_pipeline_starting")
        try:
            await container.build_daily_pipeline().run()
        except Exception:
            logger.exception("scheduled_daily_pipeline_failed")

    scheduler.add_job(job, CronTrigger.from_crontab(container.settings.schedule_cron), id="daily_pipeline")
    return scheduler
