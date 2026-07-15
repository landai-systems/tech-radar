from __future__ import annotations

from datetime import date

from tech_radar.domain.entities import CriticalAppraisal, DigestTheme, Paper
from tech_radar.domain.value_objects import PaperId, TechDomain

_DOMAIN_LABELS: dict[TechDomain, str] = {
    TechDomain.AI: "AI",
    TechDomain.NUCLEAR_FUSION: "Nuclear Fusion",
    TechDomain.ROBOTICS: "Robotics",
    TechDomain.QUANTUM_COMPUTING: "Quantum Computing",
}


def domain_label(domain: TechDomain) -> str:
    return _DOMAIN_LABELS.get(domain, domain.value)


def theme_domains(themes: list[DigestTheme]) -> list[TechDomain]:
    """Unique domains covered by a digest, in order of first appearance --
    used by the API to expose per-digest domain filter chips without the
    caller having to parse the rendered markdown."""
    seen: list[TechDomain] = []
    for theme in themes:
        if theme.domain not in seen:
            seen.append(theme.domain)
    return seen


def render_digest_markdown(
    digest_date: date,
    themes: list[DigestTheme],
    papers: dict[PaperId, Paper],
    appraisals: dict[PaperId, CriticalAppraisal],
) -> str:
    """Pure assembly of the final digest document. Theme narrative text is
    LLM-authored (application layer); the per-paper appraisal table below
    each theme is deterministically rendered here so rigor metadata
    (evidence type, research origin, reproducibility, peer-review status,
    hype risk) is never at the mercy of prose generation and can't be
    "written around"."""
    lines = [f"# Tech Radar Digest — {digest_date.isoformat()}", ""]

    if not themes:
        lines.append("_No relevant papers today._")
        return "\n".join(lines)

    for theme in themes:
        lines.append(f"## [{domain_label(theme.domain)}] {theme.title}")
        lines.append("")
        lines.append(theme.summary)
        lines.append("")
        if theme.hype_flags:
            lines.append(f"**Hype flags:** {', '.join(theme.hype_flags)}")
            lines.append("")
        lines.append("| Paper | Evidence | Origin | Reproducibility | Status | Hype risk |")
        lines.append("|---|---|---|---|---|---|")
        for paper_id in theme.paper_ids:
            paper = papers.get(paper_id)
            appraisal = appraisals.get(paper_id)
            title = paper.title if paper else str(paper_id)
            url = paper.url if paper else ""
            evidence = appraisal.evidence_type.value if appraisal else "unknown"
            origin = appraisal.research_origin.value if appraisal else "unknown"
            reproducibility = appraisal.reproducibility.value if appraisal else "unknown"
            status = appraisal.peer_review_status.value if appraisal else "unknown"
            hype = appraisal.hype_risk.value if appraisal else "unknown"
            link = f"[{title}]({url})" if url else title
            lines.append(f"| {link} | {evidence} | {origin} | {reproducibility} | {status} | {hype} |")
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
