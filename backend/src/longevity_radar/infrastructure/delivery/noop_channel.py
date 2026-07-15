from __future__ import annotations

import structlog

from longevity_radar.domain.entities import Digest

logger = structlog.get_logger(__name__)


class NoopDeliveryChannel:
    """Default delivery: the digest is already persisted and servable via
    the API/frontend, so 'delivery' here is just an observability log line."""

    async def send_digest(self, digest: Digest) -> None:
        logger.info("digest_ready", digest_date=digest.digest_date.isoformat(), theme_count=len(digest.themes))
