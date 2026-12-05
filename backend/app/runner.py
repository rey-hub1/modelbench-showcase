"""Runner benchmark: queue, concurrency, retry, warmup, cancellation, event bus.

TODO(tahap 5): implementasi penuh. Fondasi kontrak dulu supaya route dan UI
memiliki titik masuk yang stabil.

Aturan yang sudah dikunci sebagai kontrak:
- Semaphore global (`MAX_CONCURRENCY`) dan per model
  (`MAX_CONCURRENCY_PER_MODEL`).
- Retry hanya untuk connection error, timeout, HTTP 429, dan 5xx. 4xx non-429
  tidak pernah di-retry. `Retry-After` dihormati; backoff exponential + jitter.
- Warmup dijalankan tetapi dikeluarkan dari agregat utama.
- Urutan request diacak dengan seed tetap.
- Cancellation memakai `asyncio.Event`, menutup stream aktif, mempertahankan
  hasil parsial, lalu menutup run dengan status `cancelled`.
"""

from __future__ import annotations

import asyncio
from typing import Any, Optional

from app.config import Settings
from app.router_client import RouterClient
from app.schemas import RunConfig, RunStatus


class RunManager:
    """Registry run aktif + orkestrasi eksekusi satu run."""

    def __init__(self, settings: Settings, store: Any, client: RouterClient) -> None:
        self._settings = settings
        self._store = store
        self._client = client
        self._tasks: dict[str, asyncio.Task] = {}
        self._cancels: dict[str, asyncio.Event] = {}
        self._semaphore = asyncio.Semaphore(settings.max_concurrency)
        self._per_model: dict[str, asyncio.Semaphore] = {}
        self._subscribers: dict[str, list[asyncio.Queue]] = {}

    # ── Lifecycle ─────────────────────────────────────────────────────────
    async def start_run(self, config: RunConfig) -> str:
        """TODO(tahap 5): buat run_id, tulis run.json, spawn task, kembalikan id."""
        raise NotImplementedError("start_run belum diimplementasikan (tahap 5)")

    async def cancel_run(self, run_id: str) -> bool:
        """Idempoten: set `asyncio.Event` bila run aktif; True bila ditemukan."""
        event = self._cancels.get(run_id)
        if event is None:
            return False
        event.set()
        return True

    async def shutdown(self) -> None:
        """Batalkan semua task aktif saat proses berhenti."""
        for event in self._cancels.values():
            event.set()
        for task in self._tasks.values():
            task.cancel()
        if self._tasks:
            await asyncio.gather(*self._tasks.values(), return_exceptions=True)

    # ── Event bus (SSE) ───────────────────────────────────────────────────
    def subscribe(self, run_id: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self._subscribers.setdefault(run_id, []).append(queue)
        return queue

    def unsubscribe(self, run_id: str, queue: asyncio.Queue) -> None:
        subs = self._subscribers.get(run_id)
        if subs and queue in subs:
            subs.remove(queue)
        if subs is not None and not subs:
            self._subscribers.pop(run_id, None)

    def publish(self, run_id: str, event: dict[str, Any]) -> None:
        for queue in self._subscribers.get(run_id, []):
            queue.put_nowait(event)

    # ── Status ────────────────────────────────────────────────────────────
    def status_of(self, run_id: str) -> Optional[RunStatus]:
        return RunStatus.RUNNING if run_id in self._tasks else None

    def is_active(self, run_id: str) -> bool:
        task = self._tasks.get(run_id)
        return task is not None and not task.done()
