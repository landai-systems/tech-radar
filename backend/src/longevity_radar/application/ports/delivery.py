from __future__ import annotations

from typing import Protocol

from longevity_radar.domain.entities import Digest


class DeliveryChannel(Protocol):
    async def send_digest(self, digest: Digest) -> None: ...
