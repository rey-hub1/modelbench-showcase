"""`GET /api/models` — katalog model ternormalisasi.

TODO(tahap 2): implementasi discovery + normalisasi + cache lokal dengan
timestamp, tombol refresh, dan status stale saat refresh gagal. Combo seperti
`main1` harus tetap valid walaupun capability kosong.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.schemas import ModelsResponse

router = APIRouter()


@router.get("/models", response_model=ModelsResponse)
async def list_models(
    refresh: bool = Query(False, description="Paksa refresh dari 9router"),
) -> ModelsResponse:
    raise HTTPException(
        status_code=501,
        detail="Discovery model belum diimplementasikan (tahap 2 rencana)",
    )
