from __future__ import annotations

from fastapi import Header, HTTPException, Request, status

from longevity_radar.interface.composition_root import Container


def get_container(request: Request) -> Container:
    return request.app.state.container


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
