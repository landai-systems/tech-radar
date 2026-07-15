from __future__ import annotations

from longevity_radar.domain.entities import Paper


def _dedup_key(paper: Paper) -> str:
    """Cross-source identity: DOI when present (case/scheme-insensitive),
    else normalized title. Preprints later published with a DOI on a
    different source are the main case this guards against."""
    if paper.doi:
        return paper.doi.strip().lower().removeprefix("https://doi.org/")
    return paper.normalized_title()


def dedupe_papers(papers: list[Paper]) -> list[Paper]:
    """Keep the first-seen paper per dedup key, preferring peer-reviewed
    sources over preprint servers when both are present, by processing
    PubMed/Europe PMC entries before arXiv/bioRxiv/medRxiv ones."""
    priority = {"pubmed": 0, "europepmc": 0, "biorxiv": 1, "medrxiv": 1, "arxiv": 1}
    ordered = sorted(papers, key=lambda p: priority.get(str(p.source), 2))

    seen: dict[str, Paper] = {}
    for paper in ordered:
        key = _dedup_key(paper)
        if key not in seen:
            seen[key] = paper
    return list(seen.values())
