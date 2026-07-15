from __future__ import annotations

from datetime import datetime

import structlog

from longevity_radar.application.ports.ingestion import IngestionSource
from longevity_radar.application.ports.repository import PaperRepository
from longevity_radar.domain.entities import Paper
from longevity_radar.domain.services.dedup import dedupe_papers

logger = structlog.get_logger(__name__)


class IngestDailyPapers:
    """Fan out to every configured source, drop already-known IDs (per
    source) and cross-source duplicates, persist the rest. Safe to re-run:
    a partial failure just leaves some sources' new papers un-ingested for
    the next run, nothing is double-processed."""

    def __init__(self, sources: list[IngestionSource], repository: PaperRepository) -> None:
        self._sources = sources
        self._repository = repository

    async def run(self, since: datetime) -> list[Paper]:
        new_papers: list[Paper] = []
        for source in self._sources:
            try:
                fetched = await source.fetch_since(since)
            except Exception:
                logger.exception("ingestion_source_failed", source=str(source.source))
                continue
            known_ids = await self._repository.get_known_ids(source.source)
            unseen = [p for p in fetched if p.id.external_id not in known_ids]
            logger.info(
                "ingestion_source_done",
                source=str(source.source),
                fetched=len(fetched),
                new=len(unseen),
            )
            new_papers.extend(unseen)

        deduped = dedupe_papers(new_papers)
        if deduped:
            await self._repository.save_papers(deduped)
        logger.info("ingestion_run_done", total_new=len(new_papers), after_dedup=len(deduped))
        return deduped
