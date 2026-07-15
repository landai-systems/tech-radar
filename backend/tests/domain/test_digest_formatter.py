from datetime import date, datetime, timezone

from longevity_radar.domain.entities import (
    CriticalAppraisal,
    DigestTheme,
    HypeRisk,
    ModelSystem,
    Paper,
    PeerReviewStatus,
    StudyDesign,
)
from longevity_radar.domain.services.digest_formatter import extract_preview, render_digest_markdown
from longevity_radar.domain.value_objects import PaperId, Source


def test_render_digest_markdown_empty() -> None:
    markdown = render_digest_markdown(date(2026, 1, 1), [], {}, {})
    assert "No relevant papers today" in markdown


def test_render_digest_markdown_includes_appraisal_table() -> None:
    paper_id = PaperId(Source.PUBMED, "123")
    paper = Paper(
        id=paper_id,
        title="Rapamycin extends lifespan in mice",
        abstract="...",
        authors=[],
        published_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        url="https://pubmed.ncbi.nlm.nih.gov/123/",
    )
    appraisal = CriticalAppraisal(
        paper_id=paper_id,
        study_design=StudyDesign.ANIMAL_MODEL,
        model_system=ModelSystem.ANIMAL,
        peer_review_status=PeerReviewStatus.PEER_REVIEWED,
        hype_risk=HypeRisk.MEDIUM,
        sample_size=200,
    )
    theme = DigestTheme(title="mTOR pathway", summary="Summary text", paper_ids=[paper_id])

    markdown = render_digest_markdown(date(2026, 1, 1), [theme], {paper_id: paper}, {paper_id: appraisal})

    assert "mTOR pathway" in markdown
    assert "Rapamycin extends lifespan in mice" in markdown
    assert "animal_model" in markdown
    assert "200" in markdown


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
