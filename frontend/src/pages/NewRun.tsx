/**
 * New Run: model picker, prompt suite, warmup/repetition/concurrency,
 * estimasi jumlah request, dan konfirmasi sebelum mulai.
 *
 * TODO(tahap 6): implementasi form lengkap + estimasi request.
 */
export default function NewRun() {
  return (
    <section>
      <h1>New Run</h1>
      <p style={{ color: "var(--mb-text-muted)" }}>
        Form benchmark (model picker, prompt suite, warmup, repetisi, concurrency) belum
        diimplementasikan. Default aman: model <code>main1</code>, concurrency 1, satu warmup,
        tiga repetisi, streaming aktif.
      </p>
    </section>
  );
}
