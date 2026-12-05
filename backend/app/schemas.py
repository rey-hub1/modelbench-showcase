"""Kontrak API ModelBench (Pydantic v2).

Mirror dari `frontend/src/api/types.ts`. Setiap perubahan kontrak harus
menyentuh kedua file. Semua dokumen tersimpan membawa `schema_version`.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

# Versi skema untuk artefak tersimpan (run.json, results.jsonl, events.jsonl,
# cache model, index.json). Naikkan saat bentuk dokumen berubah.
SCHEMA_VERSION = 1

# Model default 9router (combo). ID dikirim utuh; capability boleh kosong.
DEFAULT_MODEL = "main1"


# ── Enum ──────────────────────────────────────────────────────────────────


class RunStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"
    INTERRUPTED = "interrupted"  # proses berhenti saat run masih `running`


class ResultStatus(str, Enum):
    """Status hasil per request."""

    OK = "ok"
    CONNECT_ERROR = "connect_error"
    TIMEOUT_CONNECT = "timeout_connect"
    TIMEOUT_TTFT = "timeout_ttft"
    TIMEOUT_TOTAL = "timeout_total"
    RATE_LIMITED = "rate_limited"
    HTTP_4XX = "http_4xx"
    HTTP_5XX = "http_5xx"
    STREAM_PARSE_ERROR = "stream_parse_error"
    EMPTY_RESPONSE = "empty_response"
    CANCELLED = "cancelled"


# Status yang layak di-retry: connection error, timeout, 429, 5xx.
RETRYABLE_STATUSES: frozenset[ResultStatus] = frozenset(
    {
        ResultStatus.CONNECT_ERROR,
        ResultStatus.TIMEOUT_CONNECT,
        ResultStatus.TIMEOUT_TTFT,
        ResultStatus.TIMEOUT_TOTAL,
        ResultStatus.RATE_LIMITED,
        ResultStatus.HTTP_5XX,
    }
)


class UsageSource(str, Enum):
    REAL = "real"  # usage dari backend
    ESTIMATED = "estimated"  # estimasi eksplisit, tidak disajikan sebagai aktual


class TpsSource(str, Enum):
    BACKEND = "backend"  # timings.predicted_per_second
    COMPUTED = "computed"  # completion tokens / fase setelah TTFT


class SseEventType(str, Enum):
    RUN_STARTED = "run_started"
    REQUEST_STARTED = "request_started"
    REQUEST_FINISHED = "request_finished"
    PROGRESS = "progress"
    RUN_FINISHED = "run_finished"
    ERROR = "error"


class ExportFormat(str, Enum):
    JSONL = "jsonl"
    CSV = "csv"


# ── Model catalog ─────────────────────────────────────────────────────────


class ModelCapabilities(BaseModel):
    """Metadata capability 9router bersifat non-standar dan opsional.

    Hanya untuk informasi UI, bukan syarat eksekusi. Combo seperti `main1`
    boleh memiliki capability kosong dan tetap valid.
    """

    model_config = {"extra": "allow"}

    context_length: Optional[int] = None
    max_output_tokens: Optional[int] = None
    supports_streaming: Optional[bool] = None
    supports_reasoning: Optional[bool] = None
    supports_tools: Optional[bool] = None
    supports_vision: Optional[bool] = None


class ModelInfo(BaseModel):
    """Model ternormalisasi dari `GET /v1/models` 9router."""

    id: str  # ID selalu dikirim utuh
    owned_by: Optional[str] = None
    provider: Optional[str] = None  # prefix/namespace, untuk grouping UI
    context_limit: Optional[int] = None
    output_limit: Optional[int] = None
    capabilities: Optional[ModelCapabilities] = None
    raw: Optional[dict[str, Any]] = None  # metadata 9router asli (UI only)


class ModelsResponse(BaseModel):
    schema_version: int = SCHEMA_VERSION
    models: list[ModelInfo] = Field(default_factory=list)
    fetched_at: Optional[str] = None  # ISO 8601 UTC
    stale: bool = False  # true bila refresh gagal dan memakai cache terakhir
    source: Literal["live", "cache"] = "live"
    error: Optional[str] = None


# ── Health ────────────────────────────────────────────────────────────────


class HealthResponse(BaseModel):
    schema_version: int = SCHEMA_VERSION
    app_version: str
    status: Literal["ok", "degraded", "error"]
    router_base_url: str
    router_reachable: bool
    router_ping_ms: Optional[float] = None  # HTTP latency ke /v1/models
    router_error: Optional[str] = None
    data_dir: str
    timestamp: str  # ISO 8601 UTC


# ── Benchmark config ──────────────────────────────────────────────────────


class PromptItem(BaseModel):
    id: str
    text: str
    label: Optional[str] = None
    max_tokens: Optional[int] = None  # override per prompt


class RunConfig(BaseModel):
    """Konfigurasi benchmark yang dikirim klien.

    Default kompatibel reasoning model: tanpa `temperature`.
    """

    models: list[str] = Field(default_factory=lambda: [DEFAULT_MODEL])
    prompts: list[PromptItem] = Field(default_factory=list)  # kosong = suite bawaan
    repetitions: int = Field(default=3, ge=1, le=100)
    warmup_runs: int = Field(default=1, ge=0, le=10)
    concurrency: int = Field(default=1, ge=1, le=32)
    max_tokens: int = Field(default=512, ge=1, le=32768)
    stream: bool = True
    seed: int = 20240101
    label: Optional[str] = None
    # Timeout per run (detik). None = pakai default settings.
    connect_timeout_s: Optional[float] = None
    ttft_timeout_s: Optional[float] = None
    total_timeout_s: Optional[float] = None
    max_retries: Optional[int] = None
    # Sengaja opsional dan default None agar kompatibel reasoning model.
    temperature: Optional[float] = None


class RunCreateRequest(RunConfig):
    pass


class RunCreateResponse(BaseModel):
    schema_version: int = SCHEMA_VERSION
    run_id: str
    status: RunStatus


# ── Progress & aggregates ─────────────────────────────────────────────────


class RunProgress(BaseModel):
    total_requests: int = 0
    completed_requests: int = 0
    failed_requests: int = 0
    running_requests: int = 0
    percent: float = 0.0
    current_models: list[str] = Field(default_factory=list)
    started_at: Optional[str] = None
    updated_at: Optional[str] = None


class StatsBlock(BaseModel):
    """Statistik satu metrik. Median dan p90 menjadi headline."""

    count: int = 0
    min: Optional[float] = None
    max: Optional[float] = None
    mean: Optional[float] = None
    p50: Optional[float] = None
    p90: Optional[float] = None
    p95: Optional[float] = None
    stddev: Optional[float] = None


class ModelAggregate(BaseModel):
    """Agregat non-warmup per (model_requested, model_actual)."""

    model_requested: str
    model_actual: Optional[str] = None
    listed: bool = False
    reachable: bool = False
    usable: bool = False
    success_rate: Optional[float] = None  # 0..1
    sample_count: int = 0
    retry_count: int = 0
    error_count: int = 0
    rate_limited_count: int = 0
    prompt_tokens_total: int = 0
    completion_tokens_total: int = 0
    total_tokens_total: int = 0
    usage_real_ratio: Optional[float] = None  # proporsi usage aktual vs estimated
    ttft_ms: StatsBlock = Field(default_factory=StatsBlock)
    total_ms: StatsBlock = Field(default_factory=StatsBlock)
    response_header_ms: StatsBlock = Field(default_factory=StatsBlock)
    tokens_per_second: StatsBlock = Field(default_factory=StatsBlock)


class RunAggregate(BaseModel):
    schema_version: int = SCHEMA_VERSION
    models: list[ModelAggregate] = Field(default_factory=list)
    computed_at: Optional[str] = None


# ── Run summary / detail ──────────────────────────────────────────────────


class RunSummary(BaseModel):
    schema_version: int = SCHEMA_VERSION
    run_id: str
    status: RunStatus
    label: Optional[str] = None
    created_at: str
    started_at: Optional[str] = None
    finished_at: Optional[str] = None
    model_count: int = 0
    request_count: int = 0
    concurrency: int = 1
    error: Optional[str] = None


class RunDetail(RunSummary):
    config: RunConfig
    progress: RunProgress = Field(default_factory=RunProgress)
    aggregate: Optional[RunAggregate] = None


# ── Results ───────────────────────────────────────────────────────────────


class ResultRow(BaseModel):
    """Satu baris `results.jsonl` (satu request)."""

    schema_version: int = SCHEMA_VERSION
    run_id: str
    request_index: int
    model_requested: str
    model_actual: Optional[str] = None
    prompt_id: str
    repetition: int
    is_warmup: bool = False
    status: ResultStatus
    router_ping_ms: Optional[float] = None
    response_header_ms: Optional[float] = None
    ttft_ms: Optional[float] = None
    total_ms: Optional[float] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    tokens_per_second: Optional[float] = None
    tps_source: Optional[TpsSource] = None
    prefill_tps: Optional[float] = None
    usage_source: UsageSource = UsageSource.ESTIMATED
    http_status: Optional[int] = None
    finish_reason: Optional[str] = None
    retry_count: int = 0
    error_category: Optional[str] = None
    error_message: Optional[str] = None  # sudah disanitasi
    started_at: Optional[str] = None
    finished_at: Optional[str] = None


class ResultsResponse(BaseModel):
    schema_version: int = SCHEMA_VERSION
    run_id: str
    items: list[ResultRow] = Field(default_factory=list)
    total: int = 0
    page: int = 1
    page_size: int = 50
    include_warmup: bool = False


# ── SSE payloads ──────────────────────────────────────────────────────────


class SseEvent(BaseModel):
    """Amplop event SSE. `id` dipakai untuk replay `Last-Event-ID`."""

    id: int
    type: SseEventType
    run_id: str
    timestamp: str
    data: dict[str, Any] = Field(default_factory=dict)


class RunStartedData(BaseModel):
    total_requests: int
    models: list[str]


class RequestStartedData(BaseModel):
    request_index: int
    model_requested: str
    prompt_id: str
    repetition: int
    is_warmup: bool = False


class RequestFinishedData(BaseModel):
    request_index: int
    model_requested: str
    model_actual: Optional[str] = None
    status: ResultStatus
    ttft_ms: Optional[float] = None
    total_ms: Optional[float] = None
    tokens_per_second: Optional[float] = None


class ProgressData(BaseModel):
    completed_requests: int
    total_requests: int
    failed_requests: int
    percent: float


class RunFinishedData(BaseModel):
    status: RunStatus
    completed_requests: int
    failed_requests: int


class ErrorData(BaseModel):
    message: str
    category: Optional[str] = None
