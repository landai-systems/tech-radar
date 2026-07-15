# Tech Radar

A daily radar for real progress in **AI, nuclear fusion, robotics, and
quantum computing** — built to separate signal from hype. An autonomous
agent ingests new papers and preprints from arXiv every day across all four
domains, filters them against a domain-specific topic profile, critically
appraises each one (evidence type, research origin, reproducibility,
peer-review status, hype risk), and synthesizes a concise digest grouped by
domain. A thin read-only web UI shows the digest history — filterable by
domain — and lets you ask ad-hoc questions against the accumulated corpus
(RAG over pgvector).

See [docs/ADR.md](docs/ADR.md) for the architecture (Clean Architecture
layering, folder tree, key interfaces, library rationale, and what was
deliberately deferred).

## Stack

Python 3.12 · FastAPI · httpx · SQLAlchemy (async) + PostgreSQL/pgvector ·
Alembic · Anthropic API (two-tier: Haiku for filtering, Sonnet for appraisal
and synthesis) · fastembed (local CPU embeddings, no extra API key) ·
APScheduler · structlog · React + Vite + TypeScript · uv · Docker Compose.

## Quick start (Docker Compose)

1. `cp .env.example .env`. To explore the UI without spending any LLM
   budget or needing an API key at all, set `SEED_MOCK_DATA=true` and skip
   straight to step 2 — see [Local UI preview without an API key](#local-ui-preview-without-an-api-key)
   below. Otherwise fill in `ANTHROPIC_API_KEY` and set a `POSTGRES_PASSWORD`.
2. `docker compose up --build`
3. Frontend: http://localhost — Backend API docs: http://localhost:8000/docs
4. The daily pipeline runs automatically at `SCHEDULE_CRON` (default 6am
   server time). To trigger it immediately:
   ```
   curl -X POST http://localhost:8000/ingestion/run -H "X-API-Key: $INTERNAL_API_KEY"
   ```
   or, from inside the backend container: `python -m tech_radar.interface.cli ingest`.

## Local UI preview without an API key

Set `SEED_MOCK_DATA=true` in `.env` (or export it before running the
backend). On startup, the backend seeds a handful of clearly-labeled mock
digests — covering all four domains — directly into the database, bypassing
the LLM pipeline entirely. No `ANTHROPIC_API_KEY` is read, no Anthropic API
call is made, and no token budget is spent. This only seeds once (it's a
no-op if a digest already exists), so it's safe to leave off for real usage
and won't clobber real data if accidentally left on. See
`backend/src/tech_radar/infrastructure/dev/mock_seed.py`.

## Local backend development (without Docker)

```
cd backend
uv venv
uv pip install -e ".[dev]"
# Postgres with pgvector must be reachable at DATABASE_URL (see backend/pyproject.toml
# default, or export your own before running).
uv run alembic upgrade head
uv run uvicorn tech_radar.main:app --reload
uv run pytest
uv run ruff check .
uv run mypy src
```

## Local frontend development

```
cd frontend
npm install
echo "VITE_API_BASE_URL=http://localhost:8000" > .env.local
npm run dev
```

## Domains & sources

Four watched domains (`TechDomain` in `domain/value_objects.py`): **AI**,
**Nuclear Fusion**, **Robotics**, **Quantum Computing**. The sole ingestion
source is arXiv, queried across a configurable set of categories per domain
(defaults: `cs.AI,cs.LG,cs.CL` for AI, `physics.plasm-ph` for fusion,
`cs.RO` for robotics, `quant-ph` for quantum computing — see
`.env.example`). Keyword profiles per domain are likewise configurable via
`TOPIC_KEYWORDS_*` env vars.

## Cost control

Every LLM call is metered against `DAILY_COST_BUDGET_USD` (see
`application/budget.py`); a run stops synthesis once the cap is hit rather
than risk an unbounded bill. Pricing constants live in
`backend/src/tech_radar/infrastructure/llm/pricing.py` — check them
against https://docs.anthropic.com/en/docs/about-claude/pricing periodically.
The public `POST /query` endpoint (the other path that spends LLM budget) is
additionally rate-limited per client IP via `QUERY_RATE_LIMIT_PER_MINUTE`.

## Security notes

- `POST /ingestion/run` (manually triggers the paid LLM pipeline) requires
  the `X-API-Key` header once `INTERNAL_API_KEY` is set — set it before
  exposing the backend beyond `localhost`.
- `POST /query` is public (no API key — it's meant to be used from the
  frontend) but rate-limited per client IP (`QUERY_RATE_LIMIT_PER_MINUTE`)
  to bound abuse and the LLM cost it can incur.
- Digest markdown is LLM-generated from ingested abstracts; the frontend
  sanitizes it with DOMPurify before rendering to close off any injected
  markup/script vector in that content.
- No secrets are committed; `.env` is gitignored. Rotate
  `ANTHROPIC_API_KEY`/`TELEGRAM_BOT_TOKEN` if they ever leak into a commit.
- CORS is restricted to `CORS_ORIGINS`; security headers (CSP, X-Frame-Options,
  nosniff, no-referrer) are set by both the FastAPI middleware and the
  frontend's nginx config.
- No tracking/analytics is built in, and no personal data is collected
  beyond what a web server inherently logs (see the privacy policy) — this
  keeps the GDPR footprint minimal by not creating data to protect in the
  first place.

## Legal pages (German market)

The frontend includes draft `/impressum`, `/datenschutz`, and `/agb` pages
per German requirements (§ 5 DDG, GDPR/DSGVO, TDDDG), in German, English,
and Chinese, with the German version legally binding. **These are templates
with `[PLEASE FILL IN]` / `[BITTE AUSFÜLLEN]` placeholders for your real
identity/address/contact — they are a starting point, not legal advice, and
must be reviewed (ideally by a lawyer) before the app is publicly reachable.**
See [frontend/src/pages/legal/](frontend/src/pages/legal/).

## Before going to production

This project defaults to a solo/side-project deployment, not an enterprise
one — but a few things are still required before the app is reachable by
the public:

1. **Fill in the legal page placeholders** (see above) — name/address/contact
   in the legal notice, hosting provider name in the privacy policy — and
   have them reviewed.
2. **Set real secrets**: a strong, unique `POSTGRES_PASSWORD`, a random
   `INTERNAL_API_KEY`, and your real `ANTHROPIC_API_KEY`. Never commit `.env`.
3. **Terminate TLS**: this repo's bundled `frontend` nginx only serves plain
   HTTP inside the Docker network — put a reverse proxy with TLS (e.g. Caddy,
   or nginx + certbot) in front of it before exposing anything beyond
   `localhost`.
4. **Set `CORS_ORIGINS`** to your real domain (not `localhost`).
5. **Leave `SEED_MOCK_DATA=false`** (the default) so mock digests never
   appear in a production database.
6. **Back up the `pgdata` volume** (it holds your entire corpus + digest
   history) — e.g. `docker compose exec db pg_dump -U techradar tech_radar > backup.sql`.

## Status / deliberate scope cuts

See ADR §6. Full-text ingestion, the Anthropic Batch API, additional
ingestion sources beyond arXiv, and Telegram delivery are wired for but not
required by the MVP — enabling them is a config change, not a rearchitecture.
