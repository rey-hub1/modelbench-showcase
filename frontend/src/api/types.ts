/**
 * Kontrak API ModelBench (TypeScript).
 *
 * Sumber tunggal tipe bersama. Mirror Pydantic ada di
 * `backend/app/schemas.py`; setiap perubahan kontrak harus menyentuh keduanya.
 * Semua dokumen tersimpan membawa `schema_version`.
 */

export const SCHEMA_VERSION = 1;

/** Model default 9router (combo). ID dikirim utuh; capability boleh kosong. */
export const DEFAULT_MODEL = "main1";

// ── Enum ────────────────────────────────────────────────────────────────────

export type RunStatus =
  | "queued"
  | "running"
  | "completed"
  | "cancelled"
  | "failed"
  | "interrupted";

/** Status hasil per request. */
export type ResultStatus =
  | "ok"
  | "connect_error"
  | "timeout_connect"
  | "timeout_ttft"
  | "timeout_total"
  | "rate_limited"
  | "http_4xx"
  | "http_5xx"
  | "stream_parse_error"
  | "empty_response"
  | "cancelled";

/** Status yang layak di-retry: connection error, timeout, 429, 5xx. */
export const RETRYABLE_STATUSES: readonly ResultStatus[] = [
  "connect_error",
  "timeout_connect",
  "timeout_ttft",
  "timeout_total",
  "rate_limited",
  "http_5xx",
] as const;

export type UsageSource = "real" | "estimated";
export type TpsSource = "backend" | "computed";

export type SseEventType =
  | "run_started"
  | "request_started"
  | "request_finished"
  | "progress"
  | "run_finished"
  | "error";

export type ExportFormat = "jsonl" | "csv";

// ── Model catalog ───────────────────────────────────────────────────────────

/**
 * Metadata capability 9router non-standar dan opsional. Hanya untuk informasi
 * UI, bukan syarat eksekusi. Combo seperti `main1` boleh kosong dan tetap valid.
 */
export interface ModelCapabilities {
  context_length?: number | null;
  max_output_tokens?: number | null;
  supports_streaming?: boolean | null;
  supports_reasoning?: boolean | null;
  supports_tools?: boolean | null;
  supports_vision?: boolean | null;
  [key: string]: unknown;
}

export interface ModelInfo {
  /** ID selalu dikirim utuh. */
  id: string;
  owned_by?: string | null;
  /** Prefix/namespace, untuk grouping UI. */
  provider?: string | null;
  context_limit?: number | null;
  output_limit?: number | null;
  capabilities?: ModelCapabilities | null;
  /** Metadata 9router asli (UI only). */
  raw?: Record<string, unknown> | null;
}

export interface ModelsResponse {
  schema_version: number;
  models: ModelInfo[];
  /** ISO 8601 UTC */
  fetched_at?: string | null;
  /** true bila refresh gagal dan memakai cache terakhir. */
  stale: boolean;
  source: "live" | "cache";
  error?: string | null;
}

// ── Health ──────────────────────────────────────────────────────────────────

export interface HealthResponse {
  schema_version: number;
  app_version: string;
  status: "ok" | "degraded" | "error";
  router_base_url: string;
  router_reachable: boolean;
  /** HTTP latency ke /v1/models (router ping, bukan latency inferensi). */
  router_ping_ms?: number | null;
  router_error?: string | null;
  data_dir: string;
  /** ISO 8601 UTC */
  timestamp: string;
}

// ── Benchmark config ────────────────────────────────────────────────────────

export interface PromptItem {
  id: string;
  text: string;
  label?: string | null;
  /** Override per prompt. */
  max_tokens?: number | null;
}

export interface RunConfig {
  models: string[];
  /** Kosong = pakai suite bawaan. */
  prompts: PromptItem[];
  repetitions: number;
  warmup_runs: number;
  concurrency: number;
  max_tokens: number;
  stream: boolean;
  seed: number;
  label?: string | null;
  connect_timeout_s?: number | null;
  ttft_timeout_s?: number | null;
  total_timeout_s?: number | null;
  max_retries?: number | null;
  /** Opsional; default undefined agar kompatibel reasoning model. */
  temperature?: number | null;
}

export type RunCreateRequest = RunConfig;

export interface RunCreateResponse {
  schema_version: number;
  run_id: string;
  status: RunStatus;
}

// ── Progress & aggregates ───────────────────────────────────────────────────

export interface RunProgress {
  total_requests: number;
  completed_requests: number;
  failed_requests: number;
  running_requests: number;
  percent: number;
  current_models: string[];
  started_at?: string | null;
  updated_at?: string | null;
}

/** Statistik satu metrik. Median dan p90 menjadi headline. */
export interface StatsBlock {
  count: number;
  min?: number | null;
  max?: number | null;
  mean?: number | null;
  p50?: number | null;
  p90?: number | null;
  p95?: number | null;
  stddev?: number | null;
}

/** Agregat non-warmup per (model_requested, model_actual). */
export interface ModelAggregate {
  model_requested: string;
  model_actual?: string | null;
  listed: boolean;
  reachable: boolean;
  usable: boolean;
  /** 0..1 */
  success_rate?: number | null;
  sample_count: number;
  retry_count: number;
  error_count: number;
  rate_limited_count: number;
  prompt_tokens_total: number;
  completion_tokens_total: number;
  total_tokens_total: number;
  /** Proporsi usage aktual vs estimated. */
  usage_real_ratio?: number | null;
  ttft_ms: StatsBlock;
  total_ms: StatsBlock;
  response_header_ms: StatsBlock;
  tokens_per_second: StatsBlock;
}

export interface RunAggregate {
  schema_version: number;
  models: ModelAggregate[];
  computed_at?: string | null;
}

// ── Run summary / detail ────────────────────────────────────────────────────

export interface RunSummary {
  schema_version: number;
  run_id: string;
  status: RunStatus;
  label?: string | null;
  created_at: string;
  started_at?: string | null;
  finished_at?: string | null;
  model_count: number;
  request_count: number;
  concurrency: number;
  error?: string | null;
}

export interface RunDetail extends RunSummary {
  config: RunConfig;
  progress: RunProgress;
  aggregate?: RunAggregate | null;
}

// ── Results ─────────────────────────────────────────────────────────────────

/** Satu baris `results.jsonl` (satu request). */
export interface ResultRow {
  schema_version: number;
  run_id: string;
  request_index: number;
  model_requested: string;
  model_actual?: string | null;
  prompt_id: string;
  repetition: number;
  is_warmup: boolean;
  status: ResultStatus;
  router_ping_ms?: number | null;
  response_header_ms?: number | null;
  ttft_ms?: number | null;
  total_ms?: number | null;
  prompt_tokens?: number | null;
  completion_tokens?: number | null;
  total_tokens?: number | null;
  tokens_per_second?: number | null;
  tps_source?: TpsSource | null;
  prefill_tps?: number | null;
  usage_source: UsageSource;
  http_status?: number | null;
  finish_reason?: string | null;
  retry_count: number;
  error_category?: string | null;
  /** Sudah disanitasi di backend. */
  error_message?: string | null;
  started_at?: string | null;
  finished_at?: string | null;
}

export interface ResultsResponse {
  schema_version: number;
  run_id: string;
  items: ResultRow[];
  total: number;
  page: number;
  page_size: number;
  include_warmup: boolean;
}

// ── SSE payloads ────────────────────────────────────────────────────────────

/** Amplop event SSE. `id` dipakai untuk replay `Last-Event-ID`. */
export interface SseEvent {
  id: number;
  type: SseEventType;
  run_id: string;
  timestamp: string;
  data: Record<string, unknown>;
}

export interface RunStartedData {
  total_requests: number;
  models: string[];
}

export interface RequestStartedData {
  request_index: number;
  model_requested: string;
  prompt_id: string;
  repetition: number;
  is_warmup: boolean;
}

export interface RequestFinishedData {
  request_index: number;
  model_requested: string;
  model_actual?: string | null;
  status: ResultStatus;
  ttft_ms?: number | null;
  total_ms?: number | null;
  tokens_per_second?: number | null;
}

export interface ProgressData {
  completed_requests: number;
  total_requests: number;
  failed_requests: number;
  percent: number;
}

export interface RunFinishedData {
  status: RunStatus;
  completed_requests: number;
  failed_requests: number;
}

export interface ErrorData {
  message: string;
  category?: string | null;
}

// ── Results query (GET /api/runs/{id}/results) ──────────────────────────────

export interface ResultsQuery {
  page?: number;
  page_size?: number;
  model?: string;
  status?: ResultStatus;
  include_warmup?: boolean;
  sort?: keyof ResultRow;
  order?: "asc" | "desc";
}
