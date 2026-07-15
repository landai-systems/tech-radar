from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Source(StrEnum):
    ARXIV = "arxiv"
    BIORXIV = "biorxiv"
    MEDRXIV = "medrxiv"
    PUBMED = "pubmed"
    EUROPEPMC = "europepmc"


@dataclass(frozen=True, slots=True)
class PaperId:
    """Composite identity of a paper as seen at its origin source.

    Cross-source de-duplication (same paper on bioRxiv and PubMed) is a
    separate concern, handled by `domain.services.dedup` via DOI/title
    matching -- PaperId intentionally stays a thin per-source key so
    ingestion idempotency checks stay O(1) against the DB unique constraint.
    """

    source: Source
    external_id: str

    def __str__(self) -> str:
        return f"{self.source}:{self.external_id}"
