from __future__ import annotations

from datetime import date

from longevity_radar.domain.entities import CriticalAppraisal, DigestTheme, Paper
from longevity_radar.domain.value_objects import PaperId


def render_digest_markdown(
    digest_date: date,
    themes: list[DigestTheme],
    papers: dict[PaperId, Paper],
    appraisals: dict[PaperId, CriticalAppraisal],
) -> str:
    """Pure assembly of the final digest document. Theme narrative text is
    LLM-authored (application layer); the per-paper appraisal table below
    each theme is deterministically rendered here so rigor metadata (study
    design, model system, sample size, peer-review status, hype risk) is
    never at the mercy of prose generation and can't be "written around"."""
    lines = [f"# Longevity Radar Digest — {digest_date.isoformat()}", ""]

    if not themes:
        lines.append("_No relevant papers today._")
        return "\n".join(lines)

    for theme in themes:
        lines.append(f"## {theme.title}")
        lines.append("")
        lines.append(theme.summary)
        lines.append("")
        if theme.hype_flags:
            lines.append(f"**Hype flags:** {', '.join(theme.hype_flags)}")
            lines.append("")
        lines.append("| Paper | Design | Model system | Sample size | Status | Hype risk |")
        lines.append("|---|---|---|---|---|---|")
        for paper_id in theme.paper_ids:
            paper = papers.get(paper_id)
            appraisal = appraisals.get(paper_id)
            title = paper.title if paper else str(paper_id)
            url = paper.url if paper else ""
            design = appraisal.study_design.value if appraisal else "unknown"
            model_system = appraisal.model_system.value if appraisal else "unknown"
            sample_size = str(appraisal.sample_size) if appraisal and appraisal.sample_size else "n/a"
            status = appraisal.peer_review_status.value if appraisal else "unknown"
            hype = appraisal.hype_risk.value if appraisal else "unknown"
            link = f"[{title}]({url})" if url else title
            lines.append(f"| {link} | {design} | {model_system} | {sample_size} | {status} | {hype} |")
        lines.append("")

    return "\n".join(lines)


def extract_preview(themes: list[DigestTheme], max_length: int = 160) -> str | None:
    """First theme's summary, trimmed to a teaser length for list views --
    lets a reader decide whether to open a digest without opening it."""
    if not themes or not themes[0].summary:
        return None
    summary = " ".join(themes[0].summary.split())
    if len(summary) <= max_length:
        return summary
    truncated = summary[:max_length].rsplit(" ", 1)[0]
    return f"{truncated}…"
