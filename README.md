# ModelBench

Aplikasi lokal untuk menguji kesehatan dan performa model AI yang diekspos oleh
**9router** melalui endpoint [OI]-compatible di `http://127.0.0.1:20128/v1`.

ModelBench tidak menghubungi provider secara langsung dan **tidak** membaca
database, JWT secret, CLI secret, atau katalog internal 9router. Semua interaksi
dilakukan lewat HTTP [OI]-compatible yang sama seperti klien lain.

> Status: fondasi (root structure + shared contract). Belum ada benchmark nyata.

## Fitur yang direncanakan

- Discovery model dari `GET /v1/models` (termasuk combo seperti `main1`).
- Health check dan router ping 9router.
- Benchmark adil: warmup, repetisi, concurrency, seed tetap, urutan diacak.
- Metrik: router ping, response header latency, TTFT, total latency, throughput
  token, usage, error, availability, success rate, dan histori.
- Dashboard React dengan tema light/dark.

## Arsitektur

```text
modelbench/
  backend/            FastAPI + httpx.AsyncClient + Pydantic v2
    app/
      config.py       settings + validasi base URL (loopback-only default)
      schemas.py      kontrak API (mirror dari frontend/src/api/types.ts)
      router_client.py  discovery, health, streaming completion
      runner.py       queue, concurrency, retry, warmup, cancellation, event bus
      metrics.py      definisi + agregasi statistik
      store.py        JSON/JSONL store, atomic write, recovery
      security.py     redaksi secret, URL guard, path validation
      routes/         health.py, models.py, runs.py (+ SSE)
  frontend/           Vite + React + TypeScript + React Router + Recharts
    src/
      api/            client.ts, types.ts, sse.ts
      pages/          Dashboard, NewRun, RunDetail, History, Models
      components/     ModelPicker, RunForm, RunProgress, KpiRow, ...
      theme/tokens.css
      lib/            format.ts, palette.ts, filters.ts
  data/               penyimpanan lokal (gitignored)
  e2e/                Playwright
```

Backend bind default hanya ke `127.0.0.1`; Vite mem-proxy `/api` ke FastAPI.

## Setup

### Prasyarat

- Python 3.11+
- Node.js 20+
- 9router berjalan di `http://127.0.0.1:20128`

### Konfigurasi

```bash
cp .env.example .env
```

Default aman sudah terisi (`ROUTER_BASE_URL=http://127.0.0.1:20128/v1`,
`APP_HOST=127.0.0.1`, `APP_PORT=8077`). `ROUTER_API_KEY` opsional dan tidak
pernah dikirim ke UI atau log.

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8077 --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Buka `http://127.0.0.1:5173`. Vite mem-proxy `/api` ke `http://127.0.0.1:8077`.

### macOS shortcut

`./start.command` menyalakan backend dan frontend sekaligus.

## Kontrak API (ringkas)

| Method | Path | Fungsi |
|---|---|---|
| GET | `/api/health` | status app, reachability 9router, router ping, versi |
| GET | `/api/models?refresh=false` | katalog model ternormalisasi |
| POST | `/api/runs` | mulai benchmark async, `202` + `run_id` |
| GET | `/api/runs` | histori ringkas |
| GET | `/api/runs/{run_id}` | status, konfigurasi, progres, agregat |
| GET | `/api/runs/{run_id}/results` | hasil mentah (pagination/filter/sort) |
| GET | `/api/runs/{run_id}/events` | SSE progres live |
| POST | `/api/runs/{run_id}/cancel` | pembatalan idempoten |
| DELETE | `/api/runs/{run_id}` | hapus artefak run |
| GET | `/api/runs/{run_id}/export?format=jsonl\|csv` | ekspor hasil |

Sumber tunggal tipe bersama ada di `frontend/src/api/types.ts`; mirror Pydantic
ada di `backend/app/schemas.py`. Perubahan kontrak harus menyentuh keduanya.

## Keamanan

- Base URL default hanya menerima loopback; akses remote harus diaktifkan
  eksplisit lewat env.
- `ROUTER_API_KEY` tidak pernah dikirim ke UI atau log.
- Body error disanitasi (redaksi Bearer/API key/secret, panjang dibatasi).
- Export CSV dilindungi dari formula injection.
- Path run divalidasi sebagai UUID sebelum menyentuh filesystem.

## Lisensi

Belum ditentukan.

## Tampilan

![Tampilan ModelBench 1](screenshots/tampilan-1.webp)
