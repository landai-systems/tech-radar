from datetime import date, datetime, timezone

from tech_radar.domain.entities import (
    CriticalAppraisal,
    DigestTheme,
    EvidenceType,
    HypeRisk,
    Paper,
    PeerReviewStatus,
    ReproducibilityStatus,
    ResearchOrigin,
)
from tech_radar.domain.services.digest_formatter import (
    extract_preview,
    render_digest_markdown,
    theme_domains,
)
from tech_radar.domain.value_objects import PaperId, Source, TechDomain


def test_render_digest_markdown_empty() -> None:
    markdown = render_digest_markdown(date(2026, 1, 1), [], {}, {})
    assert "No relevant papers today" in markdown


def test_render_digest_markdown_includes_appraisal_table_and_domain_badge() -> None:
    paper_id = PaperId(Source.ARXIV, "2601.00001")
    paper = Paper(
        id=paper_id,
        title="Scaling laws for sparse transformers",
        abstract="...",
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://arxiv.org/abs/2601.00001",
    )
    appraisal = CriticalAppraisal(
        paper_id=paper_id,
        evidence_type=EvidenceType.BENCHMARK_RESULT,
        research_origin=ResearchOrigin.INDUSTRY_LAB,
        reproducibility=ReproducibilityStatus.CODE_AVAILABLE,
        peer_review_status=PeerReviewStatus.PREPRINT,
        hype_risk=HypeRisk.MEDIUM,
    )
    theme = DigestTheme(
        title="Sparse attention keeps improving",
        summary="Summary text",
        paper_ids=[paper_id],
        domain=TechDomain.AI,
    )

    markdown = render_digest_markdown(date(2026, 1, 1), [theme], {paper_id: paper}, {paper_id: appraisal})

    assert "[AI] Sparse attention keeps improving" in markdown
    assert "Scaling laws for sparse transformers" in markdown
    assert "benchmark_result" in markdown
    assert "code_available" in markdown


def test_theme_domains_dedupes_and_preserves_order() -> None:
    themes = [
        DigestTheme(title="A", summary="", paper_ids=[], domain=TechDomain.AI),
        DigestTheme(title="B", summary="", paper_ids=[], domain=TechDomain.ROBOTICS),
        DigestTheme(title="C", summary="", paper_ids=[], domain=TechDomain.AI),
    ]

    assert theme_domains(themes) == [TechDomain.AI, TechDomain.ROBOTICS]


def test_extract_preview_returns_none_when_no_themes() -> None:
    assert extract_preview([]) is None


def test_extract_preview_returns_first_theme_summary_when_short() -> None:
    theme = DigestTheme(title="T", summary="Short summary.", paper_ids=[])
    assert extract_preview([theme]) == "Short summary."


def test_extract_preview_truncates_on_word_boundary() -> None:
    long_summary = " ".join(["word"] * 50)
    theme = DigestTheme(title="T", summary=long_summary, paper_ids=[])

    preview = extract_preview([theme], max_length=20)

    assert preview is not None
    assert preview.endswith("…")
    assert len(preview) <= 21
    assert " word " not in preview[-2:]
