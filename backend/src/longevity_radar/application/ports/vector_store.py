from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from longevity_radar.domain.value_objects import PaperId


@dataclass(frozen=True, slots=True)
class VectorSearchResult:
    paper_id: PaperId
    text: str
    score: float
    metadata: dict


class VectorStore(Protocol):
    async def upsert(
        self, paper_id: PaperId, embedding: list[float], text: str, metadata: dict
    ) -> None: ...

    async def similarity_search(
        self, query_embedding: list[float], top_k: int
    ) -> list[VectorSearchResult]: ...
