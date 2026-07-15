from __future__ import annotations

import httpx
import structlog

from longevity_radar.domain.entities import Digest

logger = structlog.get_logger(__name__)

_TELEGRAM_MESSAGE_LIMIT = 4000  # Telegram's hard cap is 4096 chars; leave headroom.


class TelegramDeliveryChannel:
    """Opt-in via ENABLE_TELEGRAM_DELIVERY; disabled by default. Demonstrates
    the extension point from the spec without coupling the pipeline to any
    specific external channel -- swap for a WhatsApp webhook by implementing
    the same `DeliveryChannel` protocol."""

    def __init__(self, client: httpx.AsyncClient, bot_token: str, chat_id: str) -> None:
        self._client = client
        self._bot_token = bot_token
        self._chat_id = chat_id

    async def send_digest(self, digest: Digest) -> None:
        text = digest.markdown[:_TELEGRAM_MESSAGE_LIMIT]
        url = f"https://api.telegram.org/bot{self._bot_token}/sendMessage"
        try:
            response = await self._client.post(
                url, json={"chat_id": self._chat_id, "text": text, "parse_mode": "Markdown"}, timeout=15.0
            )
            response.raise_for_status()
        except httpx.HTTPError:
            logger.exception("telegram_delivery_failed", digest_date=digest.digest_date.isoformat())
