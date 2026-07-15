from datetime import datetime, timezone

import httpx
import pytest
import respx

from longevity_radar.infrastructure.ingestion.arxiv_source import ArxivSource

_ATOM_FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2601.00001v1</id>
    <title>Epigenetic clocks and cellular reprogramming</title>
    <summary>We investigate epigenetic clocks in reprogrammed cells.</summary>
    <published>2026-01-05T00:00:00Z</published>
    <author><name>Jane Doe</name></author>
    <category term="q-bio.MN" />
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2500.00002v1</id>
    <title>Old unrelated paper</title>
    <summary>Old.</summary>
    <published>2020-01-01T00:00:00Z</published>
    <author><name>John Roe</name></author>
    <category term="q-bio.OT" />
  </entry>
</feed>
"""


@pytest.mark.asyncio
async def test_arxiv_source_parses_entries_and_filters_by_date() -> None:
    async with httpx.AsyncClient() as client:
        with respx.mock:
            respx.get("https://export.arxiv.org/api/query").mock(
                return_value=httpx.Response(200, text=_ATOM_FIXTURE)
            )
            source = ArxivSource(client)
            papers = await source.fetch_since(datetime(2025, 1, 1, tzinfo=timezone.utc))

    assert len(papers) == 1
    assert papers[0].title == "Epigenetic clocks and cellular reprogramming"
    assert papers[0].id.external_id == "2601.00001v1"
    assert papers[0].authors[0].name == "Jane Doe"
    assert "q-bio.MN" in papers[0].raw_categories
