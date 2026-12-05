#!/usr/bin/env bash
# ModelBench — macOS launcher
# Menyalakan backend FastAPI dan frontend Vite sekaligus, lalu membuka browser.
# Hentikan dengan Ctrl-C di terminal ini.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
APP_HOST="${APP_HOST:-127.0.0.1}"
APP_PORT="${APP_PORT:-8077}"

cleanup() {
  echo ""
  echo "Menghentikan ModelBench..."
  [[ -n "${BACK_PID:-}" ]] && kill "$BACK_PID" 2>/dev/null || true
  [[ -n "${FRONT_PID:-}" ]] && kill "$FRONT_PID" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

# --- Backend venv ---
if [[ ! -d "$BACKEND/.venv" ]]; then
  echo "Membuat virtualenv backend..."
  python3 -m venv "$BACKEND/.venv"
fi
# shellcheck disable=SC1091
source "$BACKEND/.venv/bin/activate"

if [[ ! -f "$BACKEND/.venv/.deps-installed" ]]; then
  echo "Memasang dependensi backend..."
  pip install --quiet --upgrade pip
  pip install --quiet -r "$BACKEND/requirements.txt"
  touch "$BACKEND/.venv/.deps-installed"
fi

echo "Menyalakan backend di http://$APP_HOST:$APP_PORT ..."
(cd "$BACKEND" && uvicorn app.main:app --host "$APP_HOST" --port "$APP_PORT") &
BACK_PID=$!

# --- Frontend ---
if [[ ! -d "$FRONTEND/node_modules" ]]; then
  echo "Memasang dependensi frontend..."
  (cd "$FRONTEND" && npm install)
fi

echo "Menyalakan frontend Vite..."
(cd "$FRONTEND" && npm run dev) &
FRONT_PID=$!

echo ""
echo "ModelBench berjalan. Buka http://127.0.0.1:5173"
echo "Tekan Ctrl-C untuk berhenti."
wait
