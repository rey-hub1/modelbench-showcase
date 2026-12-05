"""Definisi metrik dan agregasi statistik.

Kontrak metrik (lihat rencana bagian 4):
- `router_ping_ms`       : latency health `GET /v1/models` ke 9router.
- `response_header_ms`   : waktu hingga status/header respons inferensi.
- `ttft_ms`              : waktu hingga delta pertama yang benar-benar berisi
                           content/reasoning (chunk role-only tidak dihitung).
- `total_ms`             : waktu hingga `[DONE]` / stream selesai.
- `tokens_per_second`    : prioritaskan `timings.predicted_per_second`; bila
                           tidak ada, hitung dan tandai `computed`.
- `prefill_tps`          : hanya diisi bila backend mengirim
                           `timings.prompt_per_second`.

Median (p50) dan p90 menjadi headline karena distribusi latency cenderung
miring; mean hanya pendamping. Warmup dikeluarkan dari agregat utama.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable, Sequence
from typing import Optional

from app.schemas import ModelAggregate, StatsBlock

# Nama field metrik yang diagregasi ke `StatsBlock`.
STAT_FIELDS: tuple[str, ...] = (
    "ttft_ms",
    "total_ms",
    "response_header_ms",
    "tokens_per_second",
)


def percentile(values: Sequence[float], p: float) -> Optional[float]:
    """Persentil dengan interpolasi linear (metode yang sama dengan numpy).

    `p` dalam 0..100. Mengembalikan `None` untuk input kosong.
    """
    if not values:
        return None
    if len(values) == 1:
        return float(values[0])
    ordered = sorted(float(v) for v in values)
    rank = (p / 100.0) * (len(ordered) - 1)
    low = math.floor(rank)
    high = math.ceil(rank)
    if low == high:
        return ordered[low]
    weight = rank - low
    return ordered[low] * (1.0 - weight) + ordered[high] * weight


def compute_stats_block(values: Iterable[float]) -> StatsBlock:
    """Bangun `StatsBlock` dari sampel mentah (None/NaN dibuang)."""
    clean = [float(v) for v in values if v is not None and not math.isnan(float(v))]
    if not clean:
        return StatsBlock(count=0)
    return StatsBlock(
        count=len(clean),
        min=round(min(clean), 4),
        max=round(max(clean), 4),
        mean=round(statistics.fmean(clean), 4),
        p50=round(percentile(clean, 50) or 0.0, 4),
        p90=round(percentile(clean, 90) or 0.0, 4),
        p95=round(percentile(clean, 95) or 0.0, 4),
        stddev=round(statistics.pstdev(clean), 4) if len(clean) > 1 else 0.0,
    )


def compute_tps_from_phase(
    completion_tokens: Optional[int], ttft_ms: Optional[float], total_ms: Optional[float]
) -> Optional[float]:
    """Throughput `computed`: completion tokens dibagi fase setelah TTFT.

    Dipakai hanya bila backend tidak mengirim `timings.predicted_per_second`.
    """
    if not completion_tokens or ttft_ms is None or total_ms is None:
        return None
    decode_ms = total_ms - ttft_ms
    if decode_ms <= 0:
        return None
    return round(completion_tokens / (decode_ms / 1000.0), 4)


def aggregate_run(
    rows: Iterable[dict],
    *,
    listed_models: Iterable[str] = (),
) -> list[ModelAggregate]:
    """Agregasi non-warmup per `(model_requested, model_actual)`.

    TODO(tahap 4): implementasi penuh (success rate, usage_real_ratio, retry
    count, error breakdown). Fondasi kontrak dulu.
    """
    raise NotImplementedError("agregasi run belum diimplementasikan (tahap 4)")


def merge_aggregates(aggregates: Iterable[ModelAggregate]) -> ModelAggregate:
    """TODO(tahap 4): gabungkan agregat parsial saat recovery."""
    raise NotImplementedError("merge agregat belum diimplementasikan (tahap 4)")
