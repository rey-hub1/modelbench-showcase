"""Routes `/api/runs*` — kontrak benchmark (stub fondasi).

TODO(tahap 4-6): implementasi store JSON/JSONL, runner, agregasi, SSE, export,
cancel, dan delete. Semua path `run_id` divalidasi sebagai UUID sebelum
menyentuh filesystem.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Response
from fastapi.responses import StreamingResponse

from app.schemas import (
    ExportFormat,
    ResultsResponse,
    RunCreateRequest,
    RunCreateResponse,
    RunDetail,
    RunSummary,
)

router = APIRouter()

_NOT_IMPLEMENTED = "Belum diimplementasikan (lihat urutan implementasi rencana)"


@router.post("/runs", response_model=RunCreateResponse, status_code=202)
async def create_run(payload: RunCreateRequest) -> RunCreateResponse:
    """Validasi konfigurasi lalu mulai benchmark asynchronous."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.get("/runs", response_model=list[RunSummary])
async def list_runs() -> list[RunSummary]:
    """Histori run ringkas."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.get("/runs/{run_id}", response_model=RunDetail)
async def get_run(run_id: str) -> RunDetail:
    """Status, konfigurasi, progres, dan agregat satu run."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.get("/runs/{run_id}/results", response_model=ResultsResponse)
async def get_run_results(
    run_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    model: str | None = Query(None),
    status: str | None = Query(None),
    include_warmup: bool = Query(False),
    sort: str = Query("request_index"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
) -> ResultsResponse:
    """Hasil mentah dengan pagination/filter/sort."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.get("/runs/{run_id}/events")
async def stream_run_events(run_id: str) -> StreamingResponse:
    """SSE progres live; heartbeat 15 detik; replay via `Last-Event-ID`."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.post("/runs/{run_id}/cancel", status_code=202)
async def cancel_run(run_id: str) -> Response:
    """Pembatalan idempoten selama run aktif."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.delete("/runs/{run_id}", status_code=204)
async def delete_run(run_id: str) -> Response:
    """Hapus artefak run setelah validasi UUID/path."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.get("/runs/{run_id}/export")
async def export_run(
    run_id: str,
    format: ExportFormat = Query(ExportFormat.JSONL),
) -> StreamingResponse:
    """Ekspor hasil; CSV dilindungi dari formula injection."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)
