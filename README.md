# Longevity Radar

Personal "scientific second brain" for aging/longevity research. An autonomous
agent that ingests new literature daily (arXiv q-bio, bioRxiv, medRxiv, PubMed,
Europe PMC), deduplicates across sources, filters it against a configurable
topic profile, critically appraises it (study design, model system, sample
size, preprint status, conflicts of interest, hype risk), and synthesizes a
concise daily digest grouped by theme — while explicitly separating signal
from hype. A thin read-only web UI shows the digest history and lets you ask
ad-hoc questions against the accumulated corpus (RAG over pgvector).

See [docs/ADR.md](docs/ADR.md) for the architecture (Clean Architecture
layering, folder tree, key interfaces, library rationale, and what was
deliberately deferred).

## Stack

Python 3.12 · FastAPI · httpx · SQLAlchemy (async) + PostgreSQL/pgvector ·
Alembic · Anthropic API (two-tier: Haiku for filtering, Sonnet for appraisal
and synthesis) · fastembed (local CPU embeddings, no extra API key) ·
APScheduler · structlog · React + Vite + TypeScript · uv · Docker Compose.

## Quick start (Docker Compose)

1. `cp .env.example .env` and fill in at least `ANTHROPIC_API_KEY` and
   `NCBI_EMAIL`. Set a `POSTGRES_PASSWORD` and, before exposing the API
   beyond `localhost`, an `INTERNAL_API_KEY`.
2. `docker compose up --build`
3. Frontend: http://localhost — Backend API docs: http://localhost:8000/docs
4. The daily pipeline runs automatically at `SCHEDULE_CRON` (default 6am
   server time). To trigger it immediately:
   ```
   curl -X POST http://localhost:8000/ingestion/run -H "X-API-Key: $INTERNAL_API_KEY"
   ```
   or, from inside the backend container: `python -m longevity_radar.interface.cli ingest`.

## Local backend development (without Docker)

```
cd backend
uv venv
uv pip install -e ".[dev]"
# Postgres with pgvector must be reachable at DATABASE_URL (see backend/pyproject.toml
# default, or export your own before running).
uv run alembic upgrade head
uv run uvicorn longevity_radar.main:app --reload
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

## VPS deployment

1. Install Docker + Docker Compose on the VPS.
2. Clone this repo, `cp .env.example .env`, fill in real secrets, set
   `CORS_ORIGINS` to your actual domain and `INTERNAL_API_KEY` to a random
   secret.
3. `docker compose up -d --build`
4. Put a reverse proxy with TLS (e.g. Caddy or nginx + certbot) in front of
   port 80 if serving over the public internet — this repo's `frontend`
   nginx only terminates plain HTTP inside the compose network.
5. Back up the `pgdata` volume (it holds your entire corpus + digest
   history) — e.g. `docker compose exec db pg_dump -U longevity longevity_radar > backup.sql`.

## Cost control

Every LLM call is metered against `DAILY_COST_BUDGET_USD` (see
`application/budget.py`); a run stops synthesis once the cap is hit rather
than risk an unbounded bill. Pricing constants live in
`backend/src/longevity_radar/infrastructure/llm/pricing.py` — check them
against https://docs.anthropic.com/en/docs/about-claude/pricing periodically.

## Legal pages (German market)

The frontend includes draft `/impressum`, `/datenschutz`, and `/agb` pages
per German requirements (§ 5 DDG, Art. 13 DSGVO). **These are templates with
`[BITTE AUSFÜLLEN]` placeholders for your real identity/address/contact —
fill them in and have them reviewed before making the app publicly
reachable.** See [frontend/src/pages/legal/](frontend/src/pages/legal/).

## Security notes

- `POST /ingestion/run` (manually triggers the paid LLM pipeline) requires
  the `X-API-Key` header once `INTERNAL_API_KEY` is set — set it before
  exposing the backend beyond `localhost`.
- Digest markdown is LLM-generated from ingested abstracts; the frontend
  sanitizes it with DOMPurify before rendering to close off any injected
  markup/script vector in that content.
- No secrets are committed; `.env` is gitignored. Rotate
  `ANTHROPIC_API_KEY`/`TELEGRAM_BOT_TOKEN` if they ever leak into a commit.
- CORS is restricted to `CORS_ORIGINS`; security headers (CSP, X-Frame-Options,
  nosniff, no-referrer) are set by both the FastAPI middleware and the
  frontend's nginx config.

## Status / deliberate scope cuts

See ADR §5. Full-text ingestion, the Anthropic Batch API, and Telegram
delivery are wired for but not required by the MVP — enabling them is a
config change, not a rearchitecture.
