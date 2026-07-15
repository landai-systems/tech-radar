from __future__ import annotations

from datetime import UTC, date, datetime, timezone

import structlog

from longevity_radar.application.ports.repository import DigestRepository, PaperRepository
from longevity_radar.domain.entities import (
    Author,
    CriticalAppraisal,
    Digest,
    DigestTheme,
    HypeRisk,
    ModelSystem,
    Paper,
    PeerReviewStatus,
    StudyDesign,
)
from longevity_radar.domain.services.digest_formatter import render_digest_markdown
from longevity_radar.domain.value_objects import PaperId, Source

logger = structlog.get_logger(__name__)

_PUBLISHED_AT = datetime(2026, 1, 1, tzinfo=timezone.utc)


def _paper(external_id: str, title: str, url: str) -> Paper:
    return Paper(
        id=PaperId(Source.PUBMED, external_id),
        title=title,
        abstract="Mock abstract for local development / UI preview purposes.",
        authors=[Author(name="J. Doe"), Author(name="A. Roe")],
        published_at=_PUBLISHED_AT,
        url=url,
        doi=None,
    )


def _appraisal(
    paper: Paper,
    *,
    study_design: StudyDesign,
    model_system: ModelSystem,
    sample_size: int | None,
    peer_review_status: PeerReviewStatus,
    hype_risk: HypeRisk,
) -> CriticalAppraisal:
    return CriticalAppraisal(
        paper_id=paper.id,
        study_design=study_design,
        model_system=model_system,
        peer_review_status=peer_review_status,
        hype_risk=hype_risk,
        sample_size=sample_size,
        notes="Mock appraisal -- not a real critical assessment.",
    )


def _build_mock_digest(today: date) -> tuple[list[Paper], Digest]:
    senolytics_papers = [
        _paper("mock-1", "Senolytic clearance extends healthspan in aged mice", "https://pubmed.ncbi.nlm.nih.gov/1/"),
        _paper("mock-2", "Dasatinib plus quercetin in early-phase human cohort", "https://pubmed.ncbi.nlm.nih.gov/2/"),
        _paper("mock-3", "Fisetin reduces senescence markers in vitro", "https://pubmed.ncbi.nlm.nih.gov/3/"),
        _paper("mock-4", "Senescent cell burden and frailty in older adults", "https://pubmed.ncbi.nlm.nih.gov/4/"),
    ]
    nad_papers = [
        _paper("mock-5", "NMN supplementation improves muscle mitochondrial function in mice", "https://pubmed.ncbi.nlm.nih.gov/5/"),
        _paper("mock-6", "12-month NR trial in healthy older adults", "https://pubmed.ncbi.nlm.nih.gov/6/"),
    ]
    papers = senolytics_papers + nad_papers

    appraisals = {
        senolytics_papers[0].id: _appraisal(
            senolytics_papers[0], study_design=StudyDesign.ANIMAL_MODEL, model_system=ModelSystem.ANIMAL,
            sample_size=40, peer_review_status=PeerReviewStatus.PEER_REVIEWED, hype_risk=HypeRisk.MEDIUM,
        ),
        senolytics_papers[1].id: _appraisal(
            senolytics_papers[1], study_design=StudyDesign.RCT, model_system=ModelSystem.HUMAN,
            sample_size=12, peer_review_status=PeerReviewStatus.PEER_REVIEWED, hype_risk=HypeRisk.HIGH,
        ),
        senolytics_papers[2].id: _appraisal(
            senolytics_papers[2], study_design=StudyDesign.IN_VITRO, model_system=ModelSystem.IN_VITRO,
            sample_size=None, peer_review_status=PeerReviewStatus.PREPRINT, hype_risk=HypeRisk.MEDIUM,
        ),
        senolytics_papers[3].id: _appraisal(
            senolytics_papers[3], study_design=StudyDesign.COHORT, model_system=ModelSystem.HUMAN,
            sample_size=310, peer_review_status=PeerReviewStatus.PEER_REVIEWED, hype_risk=HypeRisk.LOW,
        ),
        nad_papers[0].id: _appraisal(
            nad_papers[0], study_design=StudyDesign.ANIMAL_MODEL, model_system=ModelSystem.ANIMAL,
            sample_size=24, peer_review_status=PeerReviewStatus.PEER_REVIEWED, hype_risk=HypeRisk.MEDIUM,
        ),
        nad_papers[1].id: _appraisal(
            nad_papers[1], study_design=StudyDesign.RCT, model_system=ModelSystem.HUMAN,
            sample_size=140, peer_review_status=PeerReviewStatus.PEER_REVIEWED, hype_risk=HypeRisk.LOW,
        ),
    }

    themes = [
        DigestTheme(
            title="Senolytics clear aged cells, but human data still thin (mock data)",
            summary=(
                "Several new papers show senolytic compounds reduce senescent cell burden in aged "
                "mouse models, extending healthspan markers. However, only one small early-phase "
                "human trial is included, and its sample size is modest -- real translational "
                "evidence is still preliminary despite optimistic framing in some abstracts."
            ),
            paper_ids=[p.id for p in senolytics_papers],
            hype_flags=["small human sample size", "animal-to-human extrapolation"],
        ),
        DigestTheme(
            title="NAD+ precursors: strong mouse data, human evidence still mixed (mock data)",
            summary=(
                "NMN and NR supplementation robustly improve mitochondrial markers in rodent "
                "studies, but the largest human RCTs so far show only modest, inconsistent "
                "effects on functional aging outcomes."
            ),
            paper_ids=[p.id for p in nad_papers],
            hype_flags=[],
        ),
    ]

    papers_by_id = {p.id: p for p in papers}
    markdown = render_digest_markdown(today, themes, papers_by_id, appraisals)
    digest = Digest(digest_date=today, themes=themes, markdown=markdown, generated_at=datetime.now(UTC))
    return papers, digest


async def seed_mock_data_if_enabled(
    *, enabled: bool, paper_repository: PaperRepository, digest_repository: DigestRepository
) -> None:
    """Populates the database with a fixed, clearly-labeled mock digest for
    local development / UI preview -- gated by SEED_MOCK_DATA so it never
    runs against a real deployment by accident. Only seeds when no digest
    exists yet, so it doesn't clobber real data or duplicate on every
    container restart; delete the row (or the whole volume) to reseed."""
    if not enabled:
        return

    existing = await digest_repository.get_latest()
    if existing is not None:
        logger.info("mock_seed_skipped_existing_digest")
        return

    papers, digest = _build_mock_digest(date.today())
    await paper_repository.save_papers(papers)
    await digest_repository.save(digest)
    logger.info("mock_seed_completed", papers=len(papers), themes=len(digest.themes))
