from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Source(StrEnum):
    ARXIV = "arxiv"


class TechDomain(StrEnum):
    AI = "ai"
    NUCLEAR_FUSION = "nuclear_fusion"
    ROBOTICS = "robotics"
    QUANTUM_COMPUTING = "quantum_computing"


@dataclass(frozen=True, slots=True)
class PaperId:
    """Composite identity of a paper as seen at its origin source.

    Kept as a thin per-source key (rather than embedding cross-source
    identity) so ingestion idempotency checks stay O(1) against the DB
    unique constraint; cross-source de-duplication is a separate concern
    handled by `domain.services.dedup`.
    """

    source: Source
    external_id: str

    def __str__(self) -> str:
        return f"{self.source}:{self.external_id}"
