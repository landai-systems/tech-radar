from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import httpx
import structlog
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from longevity_radar.domain.entities import Author, Paper
from longevity_radar.domain.value_objects import PaperId, Source
from longevity_radar.infrastructure.ingestion.rate_limiter import AsyncRateLimiter

logger = structlog.get_logger(__name__)

_ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
_EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


class PubmedSource:
    """NCBI E-utilities. PubMed's daily volume is far too broad to ingest
    wholesale, so the esearch term itself is scoped to the topic keywords
    (title/abstract search) -- `FilterRelevantPapers` still runs its own
    finer-grained pass downstream, this just keeps ingestion volume sane.

    Rate limit: NCBI allows 3 req/s without an API key, 10 req/s with one
    (see `ncbi_api_key`); we stay well under either by throttling to 3 req/s.
    """

    source = Source.PUBMED

    def __init__(
        self,
        client: httpx.AsyncClient,
        keywords: list[str],
        email: str,
        api_key: str = "",
        retmax: int = 200,
    ) -> None:
        self._client = client
        self._keywords = keywords
        self._email = email
        self._api_key = api_key
        self._retmax = retmax
        self._rate_limiter = AsyncRateLimiter(min_interval_seconds=0.34)

    def _base_params(self) -> dict:
        params = {"db": "pubmed", "email": self._email, "tool": "longevity-radar"}
        if self._api_key:
            params["api_key"] = self._api_key
        return params

    async def fetch_since(self, since: datetime) -> list[Paper]:
        ids = await self._esearch(since)
        if not ids:
            return []
        return await self._efetch(ids)

    @retry(
        retry=retry_if_exception_type(httpx.HTTPError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
    )
    async def _esearch(self, since: datetime) -> list[str]:
        await self._rate_limiter.wait()
        term = " OR ".join(f'"{kw}"[Title/Abstract]' for kw in self._keywords)
        params = {
            **self._base_params(),
            "term": term,
            "datetype": "pdat",
            "mindate": since.strftime("%Y/%m/%d"),
            "maxdate": datetime.now(timezone.utc).strftime("%Y/%m/%d"),
            "retmax": str(self._retmax),
            "retmode": "json",
        }
        response = await self._client.get(_ESEARCH_URL, params=params, timeout=30.0)
        response.raise_for_status()
        return response.json().get("esearchresult", {}).get("idlist", [])

    @retry(
        retry=retry_if_exception_type(httpx.HTTPError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
    )
    async def _efetch(self, ids: list[str]) -> list[Paper]:
        await self._rate_limiter.wait()
        params = {**self._base_params(), "id": ",".join(ids), "rettype": "abstract", "retmode": "xml"}
        response = await self._client.get(_EFETCH_URL, params=params, timeout=30.0)
        response.raise_for_status()
        root = ET.fromstring(response.text)

        papers: list[Paper] = []
        for article in root.findall(".//PubmedArticle"):
            paper = self._parse_article(article)
            if paper is not None:
                papers.append(paper)
        return papers

    def _parse_article(self, article: ET.Element) -> Paper | None:
        pmid = article.findtext(".//PMID")
        if not pmid:
            return None

        title = (article.findtext(".//ArticleTitle") or "").strip()
        abstract_parts = [
            (node.text or "").strip() for node in article.findall(".//Abstract/AbstractText")
        ]
        abstract = " ".join(part for part in abstract_parts if part)

        authors = []
        for author_node in article.findall(".//AuthorList/Author"):
            last = author_node.findtext("LastName") or ""
            fore = author_node.findtext("ForeName") or ""
            name = f"{fore} {last}".strip()
            if name:
                authors.append(Author(name=name))

        published_at = self._parse_pub_date(article)
        if published_at is None:
            return None

        doi = None
        for eid in article.findall(".//ELocationID"):
            if eid.get("EIdType") == "doi":
                doi = eid.text
                break

        return Paper(
            id=PaperId(Source.PUBMED, pmid),
            title=title,
            abstract=abstract,
            authors=authors,
            published_at=published_at,
            url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            doi=doi,
        )

    def _parse_pub_date(self, article: ET.Element) -> datetime | None:
        date_node = article.find(".//Journal/JournalIssue/PubDate")
        if date_node is None:
            return None
        year = date_node.findtext("Year")
        month = date_node.findtext("Month") or "1"
        day = date_node.findtext("Day") or "1"
        if not year:
            return None
        try:
            month_num = int(month) if month.isdigit() else _MONTH_NAMES.get(month[:3], 1)
            return datetime(int(year), month_num, int(day), tzinfo=timezone.utc)
        except ValueError:
            return None


_MONTH_NAMES = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}
