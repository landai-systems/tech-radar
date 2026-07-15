from datetime import datetime, timezone

import httpx
import pytest
import respx

from tech_radar.infrastructure.ingestion.arxiv_source import ArxivSource

_ATOM_FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2601.00001v1</id>
    <title>Scaling laws for sparse transformer models</title>
    <summary>We investigate scaling laws for sparsely-activated transformers.</summary>
    <published>2026-01-05T00:00:00Z</published>
    <author><name>Jane Doe</name></author>
    <category term="cs.LG" />
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2500.00002v1</id>
    <title>Old unrelated paper</title>
    <summary>Old.</summary>
    <published>2020-01-01T00:00:00Z</published>
    <author><name>John Roe</name></author>
    <category term="cs.AI" />
  </entry>
</feed>
"""


@pytest.mark.asyncio
async def test_arxiv_source_parses_entries_and_filters_by_date() -> None:
    async with httpx.AsyncClient() as client:
        with respx.mock:
            route = respx.get("https://export.arxiv.org/api/query").mock(
                return_value=httpx.Response(200, text=_ATOM_FIXTURE)
            )
            source = ArxivSource(client, categories=["cs.AI", "cs.LG", "cs.RO", "quant-ph", "physics.plasm-ph"])
            papers = await source.fetch_since(datetime(2025, 1, 1, tzinfo=timezone.utc))

    assert len(papers) == 1
    assert papers[0].title == "Scaling laws for sparse transformer models"
    assert papers[0].id.external_id == "2601.00001v1"
    assert papers[0].authors[0].name == "Jane Doe"
    assert "cs.LG" in papers[0].raw_categories

    requested_query = route.calls[0].request.url.params["search_query"]
    assert requested_query == "cat:cs.AI OR cat:cs.LG OR cat:cs.RO OR cat:quant-ph OR cat:physics.plasm-ph"
