/**
 * Klien HTTP typed ke backend ModelBench.
 *
 * Semua request lewat `/api` (Vite mem-proxy ke FastAPI di 127.0.0.1:8077).
 * Tidak ada API key 9router yang pernah dikirim ke browser.
 */

import type {
  HealthResponse,
  ModelsResponse,
  ResultsQuery,
  ResultsResponse,
  RunCreateRequest,
  RunCreateResponse,
  RunDetail,
  RunSummary,
} from "./types";

const BASE = "/api";

export class ApiError extends Error {
  readonly status: number;
  readonly detail: unknown;

  constructor(status: number, detail: unknown) {
    super(typeof detail === "string" ? detail : `HTTP ${status}`);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers: {
      Accept: "application/json",
      ...(init?.body ? { "Content-Type": "application/json" } : {}),
      ...(init?.headers ?? {}),
    },
  });

  if (!res.ok) {
    let detail: unknown = res.statusText;
    try {
      const body = (await res.json()) as { detail?: unknown };
      detail = body?.detail ?? detail;
    } catch {
      /* body bukan JSON */
    }
    throw new ApiError(res.status, detail);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return (await res.json()) as T;
}

function toQuery(params: Record<string, unknown>): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === "") continue;
    search.set(key, String(value));
  }
  const qs = search.toString();
  return qs ? `?${qs}` : "";
}

export const api = {
  health(): Promise<HealthResponse> {
    return request<HealthResponse>("/health");
  },

  models(refresh = false): Promise<ModelsResponse> {
    return request<ModelsResponse>(`/models${toQuery({ refresh })}`);
  },

  createRun(payload: RunCreateRequest): Promise<RunCreateResponse> {
    return request<RunCreateResponse>("/runs", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  listRuns(): Promise<RunSummary[]> {
    return request<RunSummary[]>("/runs");
  },

  getRun(runId: string): Promise<RunDetail> {
    return request<RunDetail>(`/runs/${encodeURIComponent(runId)}`);
  },

  getResults(runId: string, query: ResultsQuery = {}): Promise<ResultsResponse> {
    return request<ResultsResponse>(
      `/runs/${encodeURIComponent(runId)}/results${toQuery({ ...query })}`,
    );
  },

  cancelRun(runId: string): Promise<void> {
    return request<void>(`/runs/${encodeURIComponent(runId)}/cancel`, {
      method: "POST",
    });
  },

  deleteRun(runId: string): Promise<void> {
    return request<void>(`/runs/${encodeURIComponent(runId)}`, {
      method: "DELETE",
    });
  },

  /** URL ekspor (biarkan browser yang mengunduh). */
  exportUrl(runId: string, format: "jsonl" | "csv" = "jsonl"): string {
    return `${BASE}/runs/${encodeURIComponent(runId)}/export${toQuery({ format })}`;
  },
};
