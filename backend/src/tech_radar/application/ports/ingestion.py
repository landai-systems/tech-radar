from __future__ import annotations

from datetime import datetime
from typing import Protocol

from tech_radar.domain.entities import Paper
from tech_radar.domain.value_objects import Source


class IngestionSource(Protocol):
    source: Source

    async def fetch_since(self, since: datetime) -> list[Paper]:
        """Return new/updated papers published since `since` (UTC). Must be
        safe to call repeatedly with an overlapping window -- the caller
        de-duplicates against already-known IDs."""
        ...
