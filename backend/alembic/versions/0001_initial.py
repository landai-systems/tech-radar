"""initial schema: papers, paper_embeddings, digests

Revision ID: 0001
Revises:
Create Date: 2026-07-15

Tech Radar's initial schema. `papers.source` is currently always "arxiv"
(the sole ingestion source); it is kept as a column rather than dropped so
additional sources can be added later without a breaking migration. Tech
domain (AI / nuclear fusion / robotics / quantum computing) is not a paper
column: a paper can span domains, and per-cluster domain assignment lives
in `digests.themes_json`, produced at synthesis time.
"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

EMBEDDING_DIM = 384


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "papers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source", sa.String(length=32), nullable=False, index=True),
        sa.Column("external_id", sa.String(length=256), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("abstract", sa.Text(), nullable=False),
        sa.Column("authors", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("doi", sa.String(length=256), nullable=True),
        sa.Column("raw_categories", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("full_text", sa.Text(), nullable=True),
        sa.UniqueConstraint("source", "external_id", name="uq_papers_source_external_id"),
    )

    op.create_table(
        "paper_embeddings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("paper_source", sa.String(length=32), nullable=False, index=True),
        sa.Column("paper_external_id", sa.String(length=256), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(EMBEDDING_DIM), nullable=False),
        sa.Column("meta", sa.JSON(), nullable=False, server_default="{}"),
        sa.UniqueConstraint("paper_source", "paper_external_id", name="uq_embeddings_paper"),
    )
    op.execute(
        "CREATE INDEX ix_paper_embeddings_embedding ON paper_embeddings "
        "USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)"
    )

    op.create_table(
        "digests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("digest_date", sa.Date(), nullable=False, unique=True),
        sa.Column("markdown", sa.Text(), nullable=False),
        sa.Column("themes_json", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("digests")
    op.execute("DROP INDEX IF EXISTS ix_paper_embeddings_embedding")
    op.drop_table("paper_embeddings")
    op.drop_table("papers")
