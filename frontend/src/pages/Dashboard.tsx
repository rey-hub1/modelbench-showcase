import { useEffect, useState } from "react";

import { api } from "../api/client";
import type { HealthResponse } from "../api/types";
import { formatMs } from "../lib/format";

/**
 * Dashboard: status 9router, router ping, dan KPI run terbaru.
 *
 * TODO(tahap 6-7): KPI run terbaru dan tren historis.
 */
export default function Dashboard() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .health()
      .then((data) => {
        if (!cancelled) setHealth(data);
      })
      .catch((err: unknown) => {
        if (!cancelled) setError(err instanceof Error ? err.message : "gagal memuat health");
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <section>
      <h1>Dashboard</h1>
      {error && <p role="alert">Error: {error}</p>}
      {!health && !error && <p>Memuat status…</p>}
      {health && (
        <dl>
          <dt>Status aplikasi</dt>
          <dd>{health.status}</dd>
          <dt>9router</dt>
          <dd>{health.router_base_url}</dd>
          <dt>Reachability</dt>
          <dd>
            {health.router_reachable ? "✓ terjangkau" : "✕ tidak terjangkau"}
            {health.router_error ? ` — ${health.router_error}` : ""}
          </dd>
          <dt>Router ping</dt>
          <dd>{formatMs(health.router_ping_ms)}</dd>
          <dt>Versi</dt>
          <dd>{health.app_version}</dd>
        </dl>
      )}
      <p style={{ color: "var(--mb-text-muted)" }}>
        KPI run terbaru dan tren historis menyusul di tahap implementasi berikutnya.
      </p>
    </section>
  );
}
