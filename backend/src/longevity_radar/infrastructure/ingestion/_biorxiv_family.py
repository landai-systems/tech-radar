from __future__ import annotations

from datetime import datetime, timezone

import httpx
import structlog
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from longevity_radar.domain.entities import Author, Paper
from longevity_radar.domain.value_objects import PaperId, Source
from longevity_radar.infrastructure.ingestion.rate_limiter import AsyncRateLimiter

logger = structlog.get_logger(__name__)

_API_URL_TEMPLATE = "https://api.biorxiv.org/details/{server}/{start}/{end}/{cursor}"


class BiorxivFamilySource:
    """Shared adapter for bioRxiv and medRxiv -- both are served by the same
    Rxivist/biorxiv.org `details` API, differing only by the `server` path
    segment. One implementation, two thin subclasses below set `source`."""

    server: str = ""
    source: Source

    def __init__(self, client: httpx.AsyncClient, page_size: int = 100) -> None:
        self._client = client
        self._page_size = page_size
        self._rate_limiter = AsyncRateLimiter(min_interval_seconds=1.0)

    async def fetch_since(self, since: datetime) -> list[Paper]:
        start = since.date().isoformat()
        end = datetime.now(timezone.utc).date().isoformat()

        papers: list[Paper] = []
        cursor = 0
        while True:
            await self._rate_limiter.wait()
            payload = await self._request(start, end, cursor)
            collection = payload.get("collection", [])
            if not collection:
                break

            for item in collection:
                paper = self._parse_item(item)
                if paper is not None and paper.published_at >= since:
                    papers.append(paper)

            messages = payload.get("messages", [{}])
            # The API returns "total" as a string (e.g. "318"), not an int.
            total = int(messages[0].get("total", 0)) if messages else 0
            cursor += len(collection)
            if cursor >= total or len(collection) < self._page_size:
                break

        return papers

    @retry(
        retry=retry_if_exception_type(httpx.HTTPError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
    )
    async def _request(self, start: str, end: str, cursor: int) -> dict:
        url = _API_URL_TEMPLATE.format(server=self.server, start=start, end=end, cursor=cursor)
        response = await self._client.get(url, timeout=30.0)
        response.raise_for_status()
        return response.json()

    def _parse_item(self, item: dict) -> Paper | None:
        doi = item.get("doi")
        if not doi:
            return None
        date_str = item.get("date")
        if not date_str:
            return None
        published_at = datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)

        author_names = [name.strip() for name in (item.get("authors") or "").split(";") if name.strip()]

        return Paper(
            id=PaperId(self.source, doi),
            title=(item.get("title") or "").strip(),
            abstract=(item.get("abstract") or "").strip(),
            authors=[Author(name=name) for name in author_names],
            published_at=published_at,
            url=f"https://doi.org/{doi}",
            doi=doi,
            raw_categories=[item.get("category", "")] if item.get("category") else [],
        )
