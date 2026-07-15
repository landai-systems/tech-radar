from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import httpx
import structlog
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from tech_radar.domain.entities import Author, Paper
from tech_radar.domain.value_objects import PaperId, Source
from tech_radar.infrastructure.ingestion.rate_limiter import AsyncRateLimiter

logger = structlog.get_logger(__name__)

_ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}
_ARXIV_API_URL = "https://export.arxiv.org/api/query"


class ArxivSource:
    """arXiv categories via the public Atom API, covering all four watched
    tech domains (see `infrastructure.config` for the category-per-domain
    mapping). arXiv recommends no more than one request per 3 seconds --
    enforced via `rate_limiter`."""

    source = Source.ARXIV

    def __init__(self, client: httpx.AsyncClient, categories: list[str], max_results: int = 100) -> None:
        self._client = client
        self._categories = categories
        self._max_results = max_results
        self._rate_limiter = AsyncRateLimiter(min_interval_seconds=3.0)

    async def fetch_since(self, since: datetime) -> list[Paper]:
        await self._rate_limiter.wait()
        response = await self._request()
        root = ET.fromstring(response.text)

        papers: list[Paper] = []
        for entry in root.findall("atom:entry", _ATOM_NS):
            paper = self._parse_entry(entry)
            if paper is not None and paper.published_at >= since:
                papers.append(paper)
        return papers

    @retry(
        retry=retry_if_exception_type(httpx.HTTPError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
    )
    async def _request(self) -> httpx.Response:
        search_query = " OR ".join(f"cat:{category}" for category in self._categories)
        response = await self._client.get(
            _ARXIV_API_URL,
            params={
                "search_query": search_query,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
                "max_results": str(self._max_results),
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response

    def _parse_entry(self, entry: ET.Element) -> Paper | None:
        arxiv_id_url = entry.findtext("atom:id", default="", namespaces=_ATOM_NS)
        if not arxiv_id_url:
            return None
        external_id = arxiv_id_url.rsplit("/abs/", 1)[-1]

        title = (entry.findtext("atom:title", default="", namespaces=_ATOM_NS) or "").strip()
        summary = (entry.findtext("atom:summary", default="", namespaces=_ATOM_NS) or "").strip()
        published_raw = entry.findtext("atom:published", default="", namespaces=_ATOM_NS)
        if not published_raw:
            return None
        published_at = datetime.fromisoformat(published_raw.replace("Z", "+00:00")).astimezone(timezone.utc)

        authors = [
            Author(name=(author.findtext("atom:name", default="", namespaces=_ATOM_NS) or "").strip())
            for author in entry.findall("atom:author", _ATOM_NS)
        ]
        categories = [
            cat.get("term", "") for cat in entry.findall("atom:category", _ATOM_NS) if cat.get("term")
        ]
        url = arxiv_id_url

        return Paper(
            id=PaperId(Source.ARXIV, external_id),
            title=title,
            abstract=summary,
            authors=authors,
            published_at=published_at,
            url=url,
            doi=None,
            raw_categories=categories,
        )
