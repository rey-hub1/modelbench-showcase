/**
 * Koneksi SSE untuk progres run.
 *
 * Arus progres hanya server -> browser, karena itu SSE (bukan WebSocket).
 * Reconnect ditangani browser; replay terbatas dikirim server lewat
 * `Last-Event-ID`. Heartbeat 15 detik datang dari server.
 */

import type { SseEvent } from "./types";

export interface SseHandle {
  close(): void;
}

export interface SseOptions {
  /** Dipanggil untuk setiap event terparse. */
  onEvent: (event: SseEvent) => void;
  /** Dipanggil saat koneksi error (browser akan mencoba reconnect sendiri). */
  onError?: (error: Event) => void;
  /** Dipanggil saat koneksi terbuka. */
  onOpen?: () => void;
}

/** URL event run. `lastEventId` dipakai untuk replay setelah reconnect. */
export function runEventsUrl(runId: string, lastEventId?: number): string {
  const base = `/api/runs/${encodeURIComponent(runId)}/events`;
  return lastEventId === undefined ? base : `${base}?last_event_id=${lastEventId}`;
}

/**
 * Buka stream SSE untuk satu run.
 *
 * `Last-Event-ID` diatur otomatis oleh browser bila memakai EventSource;
 * parameter query disediakan untuk klien yang mengontrol replay sendiri.
 */
export function openRunEvents(runId: string, options: SseOptions): SseHandle {
  const source = new EventSource(runEventsUrl(runId));

  source.onopen = () => options.onOpen?.();
  source.onerror = (error) => options.onError?.(error);
  source.onmessage = (message) => {
    try {
      options.onEvent(JSON.parse(message.data) as SseEvent);
    } catch {
      // Abaikan frame yang tidak terparse; server tetap sumber kebenaran.
    }
  };

  return {
    close() {
      source.close();
    },
  };
}
