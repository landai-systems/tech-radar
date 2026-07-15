from __future__ import annotations

from datetime import UTC, date, datetime, timezone

import structlog

from tech_radar.application.ports.repository import DigestRepository, PaperRepository
from tech_radar.domain.entities import (
    Author,
    CriticalAppraisal,
    Digest,
    DigestTheme,
    EvidenceType,
    HypeRisk,
    Paper,
    PeerReviewStatus,
    ReproducibilityStatus,
    ResearchOrigin,
)
from tech_radar.domain.services.digest_formatter import render_digest_markdown
from tech_radar.domain.value_objects import PaperId, Source, TechDomain

logger = structlog.get_logger(__name__)

_PUBLISHED_AT = datetime(2026, 1, 1, tzinfo=timezone.utc)


def _paper(external_id: str, title: str) -> Paper:
    return Paper(
        id=PaperId(Source.ARXIV, external_id),
        title=title,
        abstract="Mock abstract for local development / UI preview purposes.",
        authors=[Author(name="J. Doe"), Author(name="A. Roe")],
        published_at=_PUBLISHED_AT,
        url=f"https://arxiv.org/abs/{external_id}",
        doi=None,
    )


def _appraisal(
    paper: Paper,
    *,
    evidence_type: EvidenceType,
    research_origin: ResearchOrigin,
    reproducibility: ReproducibilityStatus,
    peer_review_status: PeerReviewStatus,
    hype_risk: HypeRisk,
    scale_or_hardware_claim: str | None = None,
) -> CriticalAppraisal:
    return CriticalAppraisal(
        paper_id=paper.id,
        evidence_type=evidence_type,
        research_origin=research_origin,
        reproducibility=reproducibility,
        peer_review_status=peer_review_status,
        hype_risk=hype_risk,
        scale_or_hardware_claim=scale_or_hardware_claim,
        notes="Mock appraisal -- not a real critical assessment.",
    )


def _build_mock_digest(today: date) -> tuple[list[Paper], Digest]:
    ai_papers = [
        _paper("mock-ai-1", "Sparse mixture-of-experts scaling laws revisited"),
        _paper("mock-ai-2", "A 500B-parameter model claims emergent reasoning (press release)"),
        _paper("mock-ai-3", "Open replication of long-context retrieval benchmarks"),
    ]
    fusion_papers = [
        _paper("mock-fusion-1", "Stellarator confinement time improves 3x in latest run"),
        _paper("mock-fusion-2", "Tokamak startup claims net energy gain, no peer review yet"),
    ]
    robotics_papers = [
        _paper("mock-robotics-1", "Humanoid robot learns dexterous manipulation via sim-to-real transfer"),
        _paper("mock-robotics-2", "Legged locomotion policy survives unseen terrain in field trial"),
    ]
    quantum_papers = [
        _paper("mock-quantum-1", "Logical qubit error rate drops below surface-code threshold"),
        _paper("mock-quantum-2", "Startup claims 'quantum advantage' on a narrow sampling task"),
    ]
    papers = ai_papers + fusion_papers + robotics_papers + quantum_papers

    appraisals = {
        ai_papers[0].id: _appraisal(
            ai_papers[0], evidence_type=EvidenceType.BENCHMARK_RESULT, research_origin=ResearchOrigin.ACADEMIC,
            reproducibility=ReproducibilityStatus.CODE_AND_DATA_AVAILABLE,
            peer_review_status=PeerReviewStatus.PREPRINT, hype_risk=HypeRisk.LOW,
        ),
        ai_papers[1].id: _appraisal(
            ai_papers[1], evidence_type=EvidenceType.PRESS_RELEASE, research_origin=ResearchOrigin.INDUSTRY_PRODUCT_TEAM,
            reproducibility=ReproducibilityStatus.NOT_AVAILABLE, peer_review_status=PeerReviewStatus.UNKNOWN,
            hype_risk=HypeRisk.HIGH, scale_or_hardware_claim="500B parameters",
        ),
        ai_papers[2].id: _appraisal(
            ai_papers[2], evidence_type=EvidenceType.BENCHMARK_RESULT, research_origin=ResearchOrigin.COLLABORATION,
            reproducibility=ReproducibilityStatus.CODE_AND_DATA_AVAILABLE,
            peer_review_status=PeerReviewStatus.PEER_REVIEWED, hype_risk=HypeRisk.LOW,
        ),
        fusion_papers[0].id: _appraisal(
            fusion_papers[0], evidence_type=EvidenceType.EXPERIMENTAL_DEMONSTRATION, research_origin=ResearchOrigin.ACADEMIC,
            reproducibility=ReproducibilityStatus.NOT_AVAILABLE, peer_review_status=PeerReviewStatus.PEER_REVIEWED,
            hype_risk=HypeRisk.MEDIUM, scale_or_hardware_claim="confinement time 3x baseline",
        ),
        fusion_papers[1].id: _appraisal(
            fusion_papers[1], evidence_type=EvidenceType.PRESS_RELEASE, research_origin=ResearchOrigin.INDUSTRY_LAB,
            reproducibility=ReproducibilityStatus.NOT_AVAILABLE, peer_review_status=PeerReviewStatus.UNKNOWN,
            hype_risk=HypeRisk.HIGH, scale_or_hardware_claim="claimed net energy gain (Q>1)",
        ),
        robotics_papers[0].id: _appraisal(
            robotics_papers[0], evidence_type=EvidenceType.EXPERIMENTAL_DEMONSTRATION, research_origin=ResearchOrigin.ACADEMIC,
            reproducibility=ReproducibilityStatus.CODE_AVAILABLE, peer_review_status=PeerReviewStatus.PREPRINT,
            hype_risk=HypeRisk.MEDIUM,
        ),
        robotics_papers[1].id: _appraisal(
            robotics_papers[1], evidence_type=EvidenceType.EXPERIMENTAL_DEMONSTRATION, research_origin=ResearchOrigin.INDUSTRY_LAB,
            reproducibility=ReproducibilityStatus.PROMISED, peer_review_status=PeerReviewStatus.UNKNOWN,
            hype_risk=HypeRisk.MEDIUM,
        ),
        quantum_papers[0].id: _appraisal(
            quantum_papers[0], evidence_type=EvidenceType.EXPERIMENTAL_DEMONSTRATION, research_origin=ResearchOrigin.ACADEMIC,
            reproducibility=ReproducibilityStatus.CODE_AND_DATA_AVAILABLE, peer_review_status=PeerReviewStatus.PEER_REVIEWED,
            hype_risk=HypeRisk.LOW,
        ),
        quantum_papers[1].id: _appraisal(
            quantum_papers[1], evidence_type=EvidenceType.PRESS_RELEASE, research_origin=ResearchOrigin.INDUSTRY_PRODUCT_TEAM,
            reproducibility=ReproducibilityStatus.NOT_AVAILABLE, peer_review_status=PeerReviewStatus.UNKNOWN,
            hype_risk=HypeRisk.HIGH,
        ),
    }

    themes = [
        DigestTheme(
            title="Real scaling-law progress, buried under a press-release claim (mock data)",
            summary=(
                "Two papers with open code and reproducible benchmarks push mixture-of-experts "
                "scaling and long-context retrieval forward incrementally. A third, widely shared "
                "claim of a 500B-parameter model with 'emergent reasoning' has no accompanying "
                "paper, code, or benchmark -- treat it as marketing until independent evaluation "
                "appears."
            ),
            paper_ids=[p.id for p in ai_papers],
            domain=TechDomain.AI,
            hype_flags=["press release framed as research", "no independent evaluation"],
        ),
        DigestTheme(
            title="Fusion: one peer-reviewed confinement gain, one unverified net-energy claim (mock data)",
            summary=(
                "A peer-reviewed stellarator result shows a real, if incremental, 3x confinement "
                "time improvement. A separate startup's 'net energy gain' claim has not been peer "
                "reviewed or independently replicated -- historically the gap between such "
                "announcements and confirmed results has been large."
            ),
            paper_ids=[p.id for p in fusion_papers],
            domain=TechDomain.NUCLEAR_FUSION,
            hype_flags=["unverified net-energy claim"],
        ),
        DigestTheme(
            title="Robotics: sim-to-real transfer holds up in early field trials (mock data)",
            summary=(
                "Two preprints show dexterous manipulation and legged locomotion policies "
                "surviving real-world deployment beyond their training distribution. Code "
                "availability is mixed -- one is fully open, the other only promises a future "
                "release."
            ),
            paper_ids=[p.id for p in robotics_papers],
            domain=TechDomain.ROBOTICS,
            hype_flags=[],
        ),
        DigestTheme(
            title="Quantum: below-threshold error correction is real; 'advantage' claim isn't yet checked (mock data)",
            summary=(
                "A peer-reviewed result crossing the surface-code error threshold is a genuine "
                "milestone with full data available. A separate industry claim of 'quantum "
                "advantage' on a narrow sampling task lacks independent verification and should be "
                "read skeptically until replicated."
            ),
            paper_ids=[p.id for p in quantum_papers],
            domain=TechDomain.QUANTUM_COMPUTING,
            hype_flags=["unverified advantage claim"],
        ),
    ]

    papers_by_id = {p.id: p for p in papers}
    markdown = render_digest_markdown(today, themes, papers_by_id, appraisals)
    digest = Digest(digest_date=today, themes=themes, markdown=markdown, generated_at=datetime.now(UTC))
    return papers, digest


async def seed_mock_data_if_enabled(
    *, enabled: bool, paper_repository: PaperRepository, digest_repository: DigestRepository
) -> None:
    """Populates the database with a fixed, clearly-labeled mock digest
    spanning all four tracked domains, for local development / UI preview --
    gated by SEED_MOCK_DATA so it never runs against a real deployment by
    accident. The mock data is written directly to the repositories and
    never goes through the LLM pipeline, so enabling this flag costs no
    Anthropic API budget and requires no API key. Only seeds when no digest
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
