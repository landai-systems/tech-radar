from __future__ import annotations

from longevity_radar.domain.value_objects import Source
from longevity_radar.infrastructure.ingestion._biorxiv_family import BiorxivFamilySource


class MedrxivSource(BiorxivFamilySource):
    server = "medrxiv"
    source = Source.MEDRXIV
