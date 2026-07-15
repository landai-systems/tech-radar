from __future__ import annotations

from datetime import date, datetime, UTC

import structlog

from longevity_radar.application.budget import BudgetExceededError, TokenCostBudget
from longevity_radar.application.ports.delivery import DeliveryChannel
from longevity_radar.application.ports.repository import DigestRepository
from longevity_radar.application.use_cases.appraise_papers import AppraiseStudies
from longevity_radar.application.use_cases.filter_relevant_papers import FilterRelevantPapers
from longevity_radar.application.use_cases.generate_digest import GenerateDigest
from longevity_radar.application.use_cases.index_papers import IndexPapers
from longevity_radar.application.use_cases.ingest_daily_papers import IngestDailyPapers
from longevity_radar.domain.entities import Digest

logger = structlog.get_logger(__name__)


class RunDailyPipeline:
    """Orchestrates ingest -> filter -> index -> appraise -> synthesize ->
    deliver. If the LLM budget is exceeded mid-run, already-ingested and
    already-indexed papers are kept (so nothing is re-fetched tomorrow) but
    synthesis/delivery for this run is skipped -- a partial digest is worse
    than none, and cost control must be a hard stop, not a suggestion."""

    def __init__(
        self,
        ingest: IngestDailyPapers,
        filter_relevant: FilterRelevantPapers,
        index: IndexPapers,
        appraise: AppraiseStudies,
        generate_digest: GenerateDigest,
        digest_repository: DigestRepository,
        delivery: DeliveryChannel,
        budget: TokenCostBudget,
        since: datetime,
    ) -> None:
        self._ingest = ingest
        self._filter_relevant = filter_relevant
        self._index = index
        self._appraise = appraise
        self._generate_digest = generate_digest
        self._digest_repository = digest_repository
        self._delivery = delivery
        self._budget = budget
        self._since = since

    async def run(self, run_date: date | None = None) -> Digest | None:
        run_date = run_date or datetime.now(UTC).date()
        new_papers = await self._ingest.run(self._since)
        if not new_papers:
            logger.info("daily_pipeline_no_new_papers")
            return None

        try:
            assessments = await self._filter_relevant.run(new_papers)
            relevant_ids = {a.paper_id for a in assessments if a.is_relevant}
            relevant_papers = [p for p in new_papers if p.id in relevant_ids]

            await self._index.run(relevant_papers)

            appraisals = await self._appraise.run(relevant_papers)
            appraisals_by_id = {a.paper_id: a for a in appraisals}

            digest = await self._generate_digest.run(run_date, relevant_papers, appraisals_by_id)
        except BudgetExceededError:
            logger.error("daily_pipeline_budget_exceeded", spent_usd=self._budget.spent_usd)
            return None

        await self._digest_repository.save(digest)
        await self._delivery.send_digest(digest)
        logger.info(
            "daily_pipeline_done",
            new_papers=len(new_papers),
            relevant=len(relevant_papers),
            spent_usd=self._budget.spent_usd,
        )
        return digest
