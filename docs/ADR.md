# Architecture Decision Record — Longevity Radar

## 1. Layering (Clean Architecture)

```
backend/src/longevity_radar/
├── domain/            # Entities + pure logic. Zero framework imports (stdlib only).
├── application/       # Use cases + ports (Protocols). Depends only on domain.
├── infrastructure/    # Concrete adapters (DB, HTTP sources, LLM, embeddings, delivery).
├── interface/         # FastAPI routers, scheduler, CLI. Composition root wires infra -> ports.
└── main.py            # ASGI entrypoint (uvicorn target).
```

Dependency rule: `interface -> infrastructure -> application -> domain`. Domain
never imports application/infrastructure/interface. Application depends on
domain entities and its own `ports/*.py` Protocols only — never on concrete
infra classes. All wiring happens once, in
`interface/composition_root.py`.

## 2. Folder tree (full)

```
backend/
  src/longevity_radar/
    domain/
      entities.py            # Paper, RelevanceAssessment, CriticalAppraisal, Digest, DigestTheme, TopicProfile
      value_objects.py        # PaperId
      exceptions.py
      services/
        dedup.py               # cross-source de-duplication (DOI / normalized title)
        relevance.py           # keyword-matching heuristic
        digest_formatter.py    # Digest -> Markdown (pure)
    application/
      ports/
        ingestion.py            # IngestionSource
        repository.py           # PaperRepository, DigestRepository
        vector_store.py         # VectorStore
        embedding.py            # EmbeddingProvider
        llm.py                  # LLMProvider, ModelTier
        delivery.py             # DeliveryChannel
      use_cases/
        ingest_daily_papers.py
        filter_relevant_papers.py
        index_papers.py
        appraise_papers.py
        generate_digest.py
        answer_query.py
        run_daily_pipeline.py   # orchestrates the above
      budget.py                 # TokenCostBudget, BudgetExceededError
    infrastructure/
      config.py                 # pydantic-settings Settings
      logging_config.py         # structlog setup
      ingestion/
        arxiv_source.py
        biorxiv_source.py
        medrxiv_source.py
        pubmed_source.py
        europepmc_source.py
        rate_limiter.py
      persistence/
        database.py             # async SQLAlchemy engine/session
        models.py                # ORM models incl. pgvector column
        paper_repository.py
        digest_repository.py
        vector_store.py         # PgVectorStore
      embeddings/
        fastembed_provider.py
      llm/
        anthropic_provider.py
        pricing.py
        cost_tracker.py
      delivery/
        noop_channel.py
        telegram_channel.py
    interface/
      composition_root.py
      api/
        app.py
        dependencies.py
        schemas.py
        routers/{health,digests,query,ingestion}.py
      scheduler/apscheduler_job.py
      cli.py
    main.py
  tests/{domain,application,infrastructure}/...
  alembic/  (migrations incl. `CREATE EXTENSION vector`)
  pyproject.toml
  Dockerfile
frontend/            # Vite + React + TS, thin read-only client + legal pages
docker-compose.yml
.env.example
```

## 3. Key interfaces (signatures only)

```python
# application/ports/ingestion.py
class IngestionSource(Protocol):
    source: Source
    async def fetch_since(self, since: datetime) -> list[Paper]: ...

# application/ports/repository.py
class PaperRepository(Protocol):
    async def get_known_ids(self, source: Source) -> set[str]: ...
    async def save_papers(self, papers: list[Paper]) -> None: ...
    async def get_by_ids(self, paper_ids: list[PaperId]) -> list[Paper]: ...
    async def list_recent(self, since: datetime) -> list[Paper]: ...

class DigestRepository(Protocol):
    async def save(self, digest: Digest) -> None: ...
    async def get_latest(self) -> Digest | None: ...
    async def get_by_date(self, date: date) -> Digest | None: ...
    async def list_all(self, limit: int) -> list[Digest]: ...

# application/ports/vector_store.py
class VectorStore(Protocol):
    async def upsert(self, paper_id: PaperId, embedding: list[float], text: str, metadata: dict) -> None: ...
    async def similarity_search(self, query_embedding: list[float], top_k: int) -> list[VectorSearchResult]: ...

# application/ports/embedding.py
class EmbeddingProvider(Protocol):
    async def embed(self, texts: list[str]) -> list[list[float]]: ...

# application/ports/llm.py
class ModelTier(StrEnum):
    CHEAP = "cheap"
    CAPABLE = "capable"

class LLMProvider(Protocol):
    async def complete(self, *, system: str, prompt: str, tier: ModelTier, max_tokens: int) -> LLMResponse: ...
    # LLMResponse carries text, input_tokens, output_tokens, cost_usd

# application/ports/delivery.py
class DeliveryChannel(Protocol):
    async def send_digest(self, digest: Digest) -> None: ...
```

## 4. Library choices (one-liner rationale)

| Concern            | Choice                          | Rationale |
|---------------------|----------------------------------|-----------|
| Web framework       | FastAPI                         | Async-native, Pydantic-integrated, minimal ceremony for a thin read API. |
| HTTP client          | httpx (async)                    | Async, timeout/retry-friendly, one client for all ingestion sources. |
| Validation/config    | Pydantic v2 + pydantic-settings  | Typed env config and API boundary schemas; keeps domain framework-free. |
| DB + vector store    | PostgreSQL + pgvector            | You already run Postgres; avoids a second stateful service (Qdrant/Weaviate) for a single-user corpus size. |
| ORM/driver           | SQLAlchemy 2.0 (async) + asyncpg | Async-native, typed, mature migration story via Alembic. |
| Migrations           | Alembic                         | Standard companion to SQLAlchemy; needed once for the `vector` extension + schema. |
| Embeddings           | fastembed (ONNX, ~small model)   | No GPU/torch dependency (unlike sentence-transformers), small Docker image, no external API key/cost — keeps the VPS deploy to one moving part. Swappable via `EmbeddingProvider` if you later want Voyage AI embeddings. |
| LLM provider         | Anthropic (`anthropic` SDK)      | Required default; two-tier via Haiku (cheap: filtering/classification) and Sonnet (capable: appraisal/synthesis); wrapped behind `LLMProvider` so it's swappable. |
| Retry/backoff        | tenacity                        | Declarative exponential backoff for NCBI/arXiv/Anthropic calls without hand-rolled loops. |
| Scheduling           | APScheduler (in-process, async)  | Daily job runs inside the same FastAPI process — one container, no separate cron service. A `cli.py` entrypoint is also provided so you can instead drive it from host/VPS cron via `docker compose exec`, if you prefer an external scheduler later. |
| Structured logging   | structlog                        | JSON logs incl. per-run token spend, easy to grep/ship from a single VPS. |
| Frontend             | Vite + React + TypeScript         | Minimal read-only digest viewer per spec; no state library needed (server is source of truth). |
| Markdown rendering   | `marked` + `dompurify` (frontend) | Digest markdown may embed LLM-summarized abstract text; sanitize before `dangerouslySetInnerHTML` to close an XSS vector from ingested/generated content. |
| Packaging            | uv                                | Explicitly requested; fast, lockfile-based. |
| Containerization     | single docker-compose (db + backend + frontend) | Solo VPS deploy, few moving parts. |

## 5. Deliberately deferred (TODO in code, not built now)

- **Anthropic Batch API** — daily volume is small (dozens of papers); batching
  adds async-polling complexity that isn't worth it until per-run item count
  is much higher. `anthropic_provider.py` has a TODO marking the swap point.
- **Full-text ingestion** — sources mostly expose abstracts without auth;
  full text is stored as `Optional[str]` in the `Paper` entity and left
  `None` for MVP; a later adapter can populate it (e.g. via Unpaywall/PMC OA).
- **Telegram delivery** — interface + adapter exist and are wired but
  disabled by default (`ENABLE_TELEGRAM_DELIVERY=false`); enabling it is a
  config change plus a bot token, no code change.
- **Multi-topic abstraction** — topic profile is a single configurable
  keyword list, not a generic subscription system, per the single-vertical
  constraint.

## 6. Cross-cutting concerns

- **Idempotency**: `PaperRepository.get_known_ids` is checked before persisting;
  `(source, external_id)` is a DB unique constraint as a second safety net.
- **Cost control**: `TokenCostBudget` (application layer) is threaded through
  `run_daily_pipeline`; every `LLMProvider.complete` call reports cost, the
  budget raises `BudgetExceededError` once the configured daily USD cap is
  hit, aborting the remainder of that run's synthesis step gracefully (already
  -ingested/-indexed papers are kept).
- **Rate limits**: each ingestion adapter owns a `rate_limiter.py`-backed
  throttle tuned to its API's documented limits (NCBI: 3 req/s, 10 with an
  API key; arXiv: 1 req/3s recommended).
