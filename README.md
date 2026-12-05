# ModelBench

Dashboard lokal untuk memeriksa status router AI. ModelBench menghubungi router lewat API yang kompatibel dengan OpenAI. Konfigurasi bawaan mengarah ke 9router di `http://127.0.0.1:20128/v1`.

[Coba demo dengan data contoh](https://reyno-project-demos.vercel.app/modelbench/)

## Status

Dashboard sudah menampilkan apakah router bisa dihubungi dan berapa lama permintaan ke `/v1/models` berlangsung. Halaman model, formulir benchmark, histori, dan detail hasil masih berupa kerangka. Endpoint model dan benchmark mengembalikan HTTP 501.

## Jalankan secara lokal

Butuh Python 3.11+ dan Node.js 20+. Jalankan 9router di port 20128 jika ingin melihat status router terhubung.

1. Salin `.env.example` ke `.env` di root repo. Isi `ROUTER_API_KEY` kalau router memerlukannya.
2. Jalankan backend dari terminal pertama.

   ```sh
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8077
   ```

3. Jalankan frontend dari root repo di terminal kedua.

   ```sh
   cd frontend
   npm install
   npm run dev
   ```

Buka [localhost:5173](http://127.0.0.1:5173). Vite meneruskan permintaan `/api` ke FastAPI di port 8077. Pengguna macOS juga bisa menjalankan kedua proses dengan `./start.command` dari root repo ketika kedua port tersedia.

## Struktur proyek

- [Backend](backend/app) berisi health check, klien router, dan skema API. Pengaturan hanya mengizinkan alamat loopback secara bawaan. Simpan API key di `.env` agar tetap berada di backend.
- [Frontend](frontend/src) berisi dashboard React dan halaman yang sedang disiapkan. Tipe API di [frontend/src/api/types.ts](frontend/src/api/types.ts) mengikuti skema di [backend/app/schemas.py](backend/app/schemas.py).
- `GET /api/health` tersedia untuk mengecek status aplikasi, keterjangkauan router, dan waktu respons.

## Pengujian

Dari `backend/` dengan virtual environment aktif, jalankan `python -m pip install -r requirements-dev.txt` lalu `python -m pytest`. Dari `frontend/`, jalankan `npm test` untuk tes unit dan `npm run build` untuk cek tipe serta membuat build produksi.

## Tampilan

![Tampilan ModelBench 1](screenshots/tampilan-1.webp)

## Lisensi

Kode sumber proyek ini memakai [lisensi MIT](LICENSE).
