from __future__ import annotations

from tech_radar.domain.entities import Paper


def _dedup_key(paper: Paper) -> str:
    """DOI when present (case/scheme-insensitive), else normalized title.
    The same arXiv paper can appear in results for more than one queried
    category (e.g. cs.AI and cs.LG), which this also collapses."""
    if paper.doi:
        return paper.doi.strip().lower().removeprefix("https://doi.org/")
    return paper.normalized_title()


def dedupe_papers(papers: list[Paper]) -> list[Paper]:
    """Keep the first-seen paper per dedup key."""
    seen: dict[str, Paper] = {}
    for paper in papers:
        key = _dedup_key(paper)
        if key not in seen:
            seen[key] = paper
    return list(seen.values())
