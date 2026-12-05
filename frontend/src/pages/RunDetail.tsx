import { useParams } from "react-router-dom";

/**
 * Run Detail: progres SSE, cancel, KPI, distribusi latency, perbandingan model,
 * error breakdown, dan tabel hasil.
 *
 * TODO(tahap 6-7): koneksi `openRunEvents`, KPI, chart, dan tabel.
 */
export default function RunDetail() {
  const { runId } = useParams<{ runId: string }>();

  return (
    <section>
      <h1>Run Detail</h1>
      <p>
        Run ID: <code>{runId}</code>
      </p>
      <p style={{ color: "var(--mb-text-muted)" }}>
        Progres SSE, cancel, dan tabel hasil belum diimplementasikan.
      </p>
    </section>
  );
}
