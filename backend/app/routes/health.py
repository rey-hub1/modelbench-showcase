"""`GET /api/health` — status app + reachability + router ping 9router."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Request

from app.config import get_settings
from app.router_client import RouterClient
from app.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    settings = get_settings()
    client = RouterClient(settings)
    try:
        reachable, ping_ms, err = await client.ping()
    finally:
        await client.aclose()

    return HealthResponse(
        app_version=settings.app_version,
        status="ok" if reachable else "degraded",
        router_base_url=settings.router_base_url,
        router_reachable=reachable,
        router_ping_ms=ping_ms,
        router_error=err,
        data_dir=str(settings.data_path),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
