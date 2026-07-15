from __future__ import annotations

from datetime import date, datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import JSON, Date, DateTime, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

EMBEDDING_DIM = 384  # BAAI/bge-small-en-v1.5 output dimension; changing the
# embedding model requires a matching migration to alter this column.


class Base(DeclarativeBase):
    pass


class PaperModel(Base):
    __tablename__ = "papers"
    __table_args__ = (UniqueConstraint("source", "external_id", name="uq_papers_source_external_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(32), index=True)
    external_id: Mapped[str] = mapped_column(String(256))
    title: Mapped[str] = mapped_column(Text)
    abstract: Mapped[str] = mapped_column(Text)
    authors: Mapped[list] = mapped_column(JSON, default=list)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    url: Mapped[str] = mapped_column(Text)
    doi: Mapped[str | None] = mapped_column(String(256), nullable=True)
    raw_categories: Mapped[list] = mapped_column(JSON, default=list)
    full_text: Mapped[str | None] = mapped_column(Text, nullable=True)


class PaperEmbeddingModel(Base):
    __tablename__ = "paper_embeddings"
    __table_args__ = (
        UniqueConstraint("paper_source", "paper_external_id", name="uq_embeddings_paper"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    paper_source: Mapped[str] = mapped_column(String(32), index=True)
    paper_external_id: Mapped[str] = mapped_column(String(256))
    text: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list] = mapped_column(Vector(EMBEDDING_DIM))
    meta: Mapped[dict] = mapped_column(JSON, default=dict)


class DigestModel(Base):
    __tablename__ = "digests"

    id: Mapped[int] = mapped_column(primary_key=True)
    digest_date: Mapped[date] = mapped_column(Date, unique=True)
    markdown: Mapped[str] = mapped_column(Text)
    themes_json: Mapped[list] = mapped_column(JSON, default=list)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
