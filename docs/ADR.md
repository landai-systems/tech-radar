# Architecture Decision Record — Tech Radar

## 1. Layering (Clean Architecture)

```
backend/src/tech_radar/
├── domain/            # Entities + pure logic. Zero framework imports (stdlib only).
├── application/       # Use cases + ports (Protocols). Depends only on domain.
├── infrastructure/    # Concrete adapters (DB, HTTP sources, LLM, embeddings, delivery, security).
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
  src/tech_radar/
    domain/
      entities.py            # Paper, TopicProfile, RelevanceAssessment, CriticalAppraisal, Digest, DigestTheme
      value_objects.py        # PaperId, Source, TechDomain
      exceptions.py
      services/
        dedup.py               # de-duplication (DOI / normalized title)
        relevance.py           # per-domain keyword-matching heuristic
        digest_formatter.py    # Digest -> Markdown (pure), domain badges/labels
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
      config.py                 # pydantic-settings Settings (per-domain keywords/categories)
      logging_config.py         # structlog setup
      ingestion/
        arxiv_source.py         # sole ingestion source; category list is domain-configurable
        rate_limiter.py
      persistence/
        database.py             # async SQLAlchemy engine/session
        models.py                # ORM models incl. pgvector column
        paper_repository.py
        digest_repository.py    # (de)serializes DigestTheme.domain into themes_json
        vector_store.py         # PgVectorStore
      embeddings/
        fastembed_provider.py
      llm/
        anthropic_provider.py
        pricing.py
      delivery/
        noop_channel.py
        telegram_channel.py
      security/
        rate_limiter.py         # InMemoryRateLimiter, guards public POST /query
      dev/
        mock_seed.py            # SEED_MOCK_DATA fixtures, all 4 domains, no LLM calls
    interface/
      composition_root.py
      api/
        app.py                  # CORS, security headers, lifespan (mock seed + scheduler)
        dependencies.py         # get_container, require_api_key, enforce_query_rate_limit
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

## 4. Domain model: TechDomain

Four tracked domains, `domain.value_objects.TechDomain`: `AI`,
`NUCLEAR_FUSION`, `ROBOTICS`, `QUANTUM_COMPUTING`. Domain assignment happens
at two points:

- **Relevance filtering** (`filter_relevant_papers.py`): a paper is matched
  against each domain's keyword list independently — a paper can legitimately
  match more than one domain (e.g. "reinforcement learning for robotic
  manipulation" is both AI and Robotics). `RelevanceAssessment.matched_domains`
  carries the result.
- **Digest synthesis** (`generate_digest.py`): the LLM assigns exactly one
  `domain` per thematic cluster (`DigestTheme.domain`), since a digest section
  needs one primary framing even if its source papers touch more than one
  domain. This is what the frontend's domain filter and badges are built on
  (`digest_formatter.theme_domains`, exposed via the `domains` field on
  `DigestSummary`/`DigestDetail`).

`TechDomain` is not a column on the `papers` table — a paper's domain
membership is a property of *how it was assessed*, not an intrinsic,
immutable fact about the paper, so it lives in `RelevanceAssessment` (transient,
not persisted) and in `themes_json` (persisted per-digest, via the repository).

## 5. Library choices (one-liner rationale)

| Concern            | Choice                          | Rationale |
|---------------------|----------------------------------|-----------|
| Web framework       | FastAPI                         | Async-native, Pydantic-integrated, minimal ceremony for a thin read API. |
| HTTP client          | httpx (async)                    | Async, timeout/retry-friendly ingestion client. |
| Validation/config    | Pydantic v2 + pydantic-settings  | Typed env config and API boundary schemas; keeps domain framework-free. |
| DB + vector store    | PostgreSQL + pgvector            | Avoids a second stateful service (Qdrant/Weaviate) for a single-user corpus size. |
| ORM/driver           | SQLAlchemy 2.0 (async) + asyncpg | Async-native, typed, mature migration story via Alembic. |
| Migrations           | Alembic                         | Standard companion to SQLAlchemy; needed once for the `vector` extension + schema. |
| Embeddings           | fastembed (ONNX, ~small model)   | No GPU/torch dependency, small Docker image, no external API key/cost. Swappable via `EmbeddingProvider`. |
| LLM provider         | Anthropic (`anthropic` SDK)      | Two-tier via Haiku (cheap: filtering/classification) and Sonnet (capable: appraisal/synthesis); wrapped behind `LLMProvider` so it's swappable. |
| Retry/backoff        | tenacity                        | Declarative exponential backoff for arXiv/Anthropic calls without hand-rolled loops. |
| Scheduling           | APScheduler (in-process, async)  | Daily job runs inside the same FastAPI process — one container, no separate cron service. `cli.py` is also provided for host/VPS cron. |
| Structured logging   | structlog                        | JSON logs incl. per-run token spend, easy to grep/ship from a single VPS. |
| Rate limiting        | Hand-rolled `InMemoryRateLimiter` | Single-process, no Redis/third-party dependency justified for a solo-operator deploy; guards the public, LLM-cost-incurring `POST /query`. |
| Frontend             | Vite + React + TypeScript         | Minimal read-only digest viewer per spec; no state library needed (server is source of truth). |
| Markdown rendering   | `marked` + `dompurify` (frontend) | Digest markdown may embed LLM-summarized abstract text; sanitize before `dangerouslySetInnerHTML` to close an XSS vector from ingested/generated content. |
| Packaging            | uv                                | Fast, lockfile-based. |
| Containerization     | single docker-compose (db + backend + frontend) | Solo VPS deploy, few moving parts. |

## 6. Deliberately deferred (TODO in code, not built now)

- **Anthropic Batch API** — daily volume is small (dozens of papers); batching
  adds async-polling complexity that isn't worth it until per-run item count
  is much higher. `anthropic_provider.py` has a TODO marking the swap point.
- **Full-text ingestion** — arXiv mostly exposes abstracts without full text;
  `full_text` is stored as `Optional[str]` on the `Paper` entity and left
  `None` for MVP.
- **Telegram delivery** — interface + adapter exist and are wired but
  disabled by default (`ENABLE_TELEGRAM_DELIVERY=false`); enabling it is a
  config change plus a bot token, no code change.
- **Additional ingestion sources** — arXiv is the sole source for MVP
  (`Source` currently has one member, `ARXIV`); the `IngestionSource` port
  and `PaperRepository.get_known_ids(source)` are already source-scoped, so
  adding e.g. a company-blog or press-release adapter later doesn't require
  changing the port shape.

## 7. Cross-cutting concerns

- **Idempotency**: `PaperRepository.get_known_ids` is checked before persisting;
  `(source, external_id)` is a DB unique constraint as a second safety net;
  `dedupe_papers` additionally collapses the same arXiv paper returned by more
  than one queried category (e.g. cs.AI and cs.LG).
- **Cost control**: `TokenCostBudget` (application layer) is threaded through
  `run_daily_pipeline`; every `LLMProvider.complete` call reports cost, the
  budget raises `BudgetExceededError` once the configured daily USD cap is
  hit, aborting the remainder of that run's synthesis step gracefully
  (already-ingested/-indexed papers are kept). `SEED_MOCK_DATA` sidesteps the
  LLM pipeline entirely for local development, so exploring the UI costs
  nothing and needs no API key.
- **Rate limits (outbound)**: `infrastructure/ingestion/rate_limiter.py`
  throttles arXiv calls to the documented 1 req/3s.
- **Rate limits (inbound)**: `infrastructure/security/rate_limiter.py` caps
  `POST /query` per client IP (`QUERY_RATE_LIMIT_PER_MINUTE`), since it's the
  one public endpoint that triggers an LLM call per request and has no API
  key gate (unlike `POST /ingestion/run`, which is behind `X-API-Key`).
- **Security headers & CORS**: `SecurityHeadersMiddleware` in `interface/api/app.py`
  sets `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and a
  restrictive `Permissions-Policy`; CORS is allow-listed via `CORS_ORIGINS`
  (no wildcard, no credentials). `frontend/nginx.conf` additionally sets a
  `Content-Security-Policy` on the served HTML/assets.
