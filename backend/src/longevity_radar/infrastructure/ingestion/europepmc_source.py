from __future__ import annotations

from datetime import datetime, timezone

import httpx
import structlog
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from longevity_radar.domain.entities import Author, Paper
from longevity_radar.domain.value_objects import PaperId, Source
from longevity_radar.infrastructure.ingestion.rate_limiter import AsyncRateLimiter

logger = structlog.get_logger(__name__)

_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"


class EuropePmcSource:
    """Europe PMC REST search, scoped to topic keywords + a FIRST_PDATE
    range for the same reason PubMed's esearch is scoped: the full corpus is
    far too broad for daily wholesale ingestion."""

    source = Source.EUROPEPMC

    def __init__(self, client: httpx.AsyncClient, keywords: list[str], page_size: int = 100) -> None:
        self._client = client
        self._keywords = keywords
        self._page_size = page_size
        self._rate_limiter = AsyncRateLimiter(min_interval_seconds=1.0)

    async def fetch_since(self, since: datetime) -> list[Paper]:
        query = self._build_query(since)
        papers: list[Paper] = []
        cursor_mark = "*"

        while True:
            await self._rate_limiter.wait()
            payload = await self._request(query, cursor_mark)
            results = payload.get("resultList", {}).get("result", [])
            for item in results:
                paper = self._parse_item(item)
                if paper is not None:
                    papers.append(paper)

            next_cursor = payload.get("nextCursorMark")
            if not results or not next_cursor or next_cursor == cursor_mark:
                break
            cursor_mark = next_cursor

        return papers

    def _build_query(self, since: datetime) -> str:
        keyword_clause = " OR ".join(f'"{kw}"' for kw in self._keywords)
        start = since.strftime("%Y-%m-%d")
        end = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        return f"({keyword_clause}) AND FIRST_PDATE:[{start} TO {end}]"

    @retry(
        retry=retry_if_exception_type(httpx.HTTPError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
    )
    async def _request(self, query: str, cursor_mark: str) -> dict:
        params = {
            "query": query,
            "format": "json",
            "resultType": "core",
            "pageSize": str(self._page_size),
            "cursorMark": cursor_mark,
        }
        response = await self._client.get(_SEARCH_URL, params=params, timeout=30.0)
        response.raise_for_status()
        return response.json()

    def _parse_item(self, item: dict) -> Paper | None:
        external_id = item.get("id")
        if not external_id:
            return None
        date_str = item.get("firstPublicationDate")
        if not date_str:
            return None
        try:
            published_at = datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)
        except ValueError:
            return None

        author_names = [n.strip() for n in (item.get("authorString") or "").split(",") if n.strip()]
        source_id = item.get("source", "")
        pmid = item.get("pmid")
        url = f"https://europepmc.org/article/{source_id}/{external_id}" if source_id else ""

        return Paper(
            id=PaperId(Source.EUROPEPMC, pmid or external_id),
            title=(item.get("title") or "").strip(),
            abstract=(item.get("abstractText") or "").strip(),
            authors=[Author(name=name) for name in author_names],
            published_at=published_at,
            url=url,
            doi=item.get("doi"),
        )
