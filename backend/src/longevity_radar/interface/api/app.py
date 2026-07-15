from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from longevity_radar.infrastructure.config import get_settings
from longevity_radar.infrastructure.dev.mock_seed import seed_mock_data_if_enabled
from longevity_radar.infrastructure.logging_config import configure_logging
from longevity_radar.interface.api.routers import digests, health, ingestion, query
from longevity_radar.interface.composition_root import build_container
from longevity_radar.interface.scheduler.apscheduler_job import build_scheduler


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """A JSON API doesn't render HTML, but it's proxied behind the same
    origin as the frontend on the VPS deploy -- these headers cost nothing
    and close off MIME-sniffing/framing/referrer-leak classes of issue."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        return response


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    container = build_container(settings)
    app.state.container = container

    await seed_mock_data_if_enabled(
        enabled=settings.seed_mock_data,
        paper_repository=container.paper_repository,
        digest_repository=container.digest_repository,
    )

    scheduler = None
    if settings.enable_scheduler:
        scheduler = build_scheduler(container)
        scheduler.start()

    try:
        yield
    finally:
        if scheduler is not None:
            scheduler.shutdown(wait=False)
        await container.aclose()


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()

    app = FastAPI(title="Longevity Radar", version="0.1.0", lifespan=_lifespan)

    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list(),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-API-Key"],
    )

    app.include_router(health.router)
    app.include_router(digests.router)
    app.include_router(query.router)
    app.include_router(ingestion.router)

    return app


app = create_app()
