from __future__ import annotations

from fastapi import Header, HTTPException, Request, status

from tech_radar.interface.composition_root import Container


def get_container(request: Request) -> Container:
    return request.app.state.container


def _client_key(request: Request) -> str:
    """Trusts X-Forwarded-For because this API only ever runs behind the
    bundled nginx reverse proxy (see frontend/nginx.conf), which sets it
    from the real connecting peer; falls back to the direct peer address
    for local/dev runs without the proxy in front."""
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def enforce_query_rate_limit(request: Request) -> None:
    """Guards the public, LLM-cost-incurring POST /query endpoint against
    abuse -- unlike /ingestion/run, this endpoint has no API key (it's meant
    to be used from the public frontend), so rate limiting per client IP is
    the only cost control available for it."""
    container: Container = request.app.state.container
    if not container.query_rate_limiter.allow(_client_key(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many questions in a short time -- please wait a minute and try again.",
        )


def require_api_key(request: Request, x_api_key: str | None = Header(default=None)) -> None:
    """Guards cost-incurring endpoints (manual ingestion trigger). If no
    INTERNAL_API_KEY is configured, the guard is a no-op -- fine for local
    dev, but the README calls out setting it before exposing the API beyond
    localhost."""
    container: Container = request.app.state.container
    expected = container.settings.internal_api_key
    if not expected:
        return
    if x_api_key != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")
