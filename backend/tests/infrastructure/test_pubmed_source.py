from datetime import datetime, timezone

import httpx
import pytest
import respx

from longevity_radar.infrastructure.ingestion.pubmed_source import PubmedSource

_EFETCH_FIXTURE = """<?xml version="1.0"?>
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>12345</PMID>
      <Article>
        <ArticleTitle>Senolytics reduce senescent cell burden</ArticleTitle>
        <Abstract>
          <AbstractText>We show senolytics clear senescent cells in aged mice.</AbstractText>
        </Abstract>
        <AuthorList>
          <Author><LastName>Smith</LastName><ForeName>Alice</ForeName></Author>
        </AuthorList>
        <ELocationID EIdType="doi">10.1000/example</ELocationID>
        <Journal>
          <JournalIssue>
            <PubDate><Year>2026</Year><Month>Feb</Month><Day>3</Day></PubDate>
          </JournalIssue>
        </Journal>
      </Article>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>
"""


@pytest.mark.asyncio
async def test_pubmed_source_parses_articles() -> None:
    async with httpx.AsyncClient() as client:
        with respx.mock:
            respx.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi").mock(
                return_value=httpx.Response(200, json={"esearchresult": {"idlist": ["12345"]}})
            )
            respx.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi").mock(
                return_value=httpx.Response(200, text=_EFETCH_FIXTURE)
            )
            source = PubmedSource(client, keywords=["senolytics"], email="test@example.com")
            papers = await source.fetch_since(datetime(2026, 1, 1, tzinfo=timezone.utc))

    assert len(papers) == 1
    paper = papers[0]
    assert paper.id.external_id == "12345"
    assert paper.title == "Senolytics reduce senescent cell burden"
    assert paper.doi == "10.1000/example"
    assert paper.authors[0].name == "Alice Smith"
    assert paper.published_at == datetime(2026, 2, 3, tzinfo=timezone.utc)


@pytest.mark.asyncio
async def test_pubmed_source_returns_empty_when_no_hits() -> None:
    async with httpx.AsyncClient() as client:
        with respx.mock:
            respx.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi").mock(
                return_value=httpx.Response(200, json={"esearchresult": {"idlist": []}})
            )
            source = PubmedSource(client, keywords=["senolytics"], email="test@example.com")
            papers = await source.fetch_since(datetime(2026, 1, 1, tzinfo=timezone.utc))

    assert papers == []
