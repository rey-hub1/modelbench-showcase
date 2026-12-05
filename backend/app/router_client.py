"""Klien 9router ([OI]-compatible).

Fondasi kontrak. Implementasi streaming/parsing penuh menyusul di tahap 3
(lihat rencana). Gunakan raw HTTP [OI]-compatible secara sengaja: jangan pakai
SDK provider tertentu dan jangan sentuh database/secret internal 9router.
"""

from __future__ import annotations

import time
from typing import Any, Optional

import httpx

from app.config import Settings


class RouterClient:
    """Klien HTTP ke 9router. Satu instance per aplikasi (AsyncClient reuse)."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        headers: dict[str, str] = {"Accept": "application/json"}
        if settings.router_api_key:
            # Hanya dikirim ke 9router; tidak pernah masuk UI/log.
            headers["Authorization"] = f"Bearer {settings.router_api_key}"
        self._client = httpx.AsyncClient(
            base_url=settings.router_base_url,
            headers=headers,
            timeout=httpx.Timeout(
                connect=settings.connect_timeout_s,
                read=settings.total_timeout_s,
                write=settings.total_timeout_s,
                pool=settings.connect_timeout_s,
            ),
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def ping(self) -> tuple[bool, Optional[float], Optional[str]]:
        """Ukur durasi `GET /v1/models` sebagai router ping/HTTP latency.

        Return `(reachable, ping_ms, error)`. Error sudah aman untuk log.
        """
        t0 = time.perf_counter()
        try:
            resp = await self._client.get("/models")
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            if resp.status_code >= 400:
                return False, elapsed_ms, f"HTTP {resp.status_code}"
            return True, round(elapsed_ms, 2), None
        except httpx.HTTPError as exc:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return False, round(elapsed_ms, 2), type(exc).__name__

    async def fetch_models_raw(self) -> dict[str, Any]:
        """Ambil payload mentah `GET /v1/models`."""
        resp = await self._client.get("/models")
        resp.raise_for_status()
        return resp.json()

    async def stream_completion(self, payload: dict[str, Any]):
        """TODO(tahap 3): POST /chat/completions stream:true + parsing SSE.

        Kontrak: yield event terparse (delta, usage, timings, model aktual).
        """
        raise NotImplementedError("streaming completion belum diimplementasikan")
