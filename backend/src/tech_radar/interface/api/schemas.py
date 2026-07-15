from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field


class DigestSummary(BaseModel):
    digest_date: date
    theme_count: int
    generated_at: datetime
    preview: str | None = None
    domains: list[str] = Field(default_factory=list)


class DigestDetail(BaseModel):
    digest_date: date
    markdown: str
    generated_at: datetime
    domains: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str = "ok"


class QueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class SourceExcerpt(BaseModel):
    paper_id: str
    excerpt: str
    score: float
    title: str | None = None
    url: str | None = None


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceExcerpt]


class IngestionRunResponse(BaseModel):
    triggered: bool
    message: str
