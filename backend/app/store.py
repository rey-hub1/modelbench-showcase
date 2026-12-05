"""Penyimpanan lokal JSON/JSONL yang tahan crash.

Struktur data:

```text
data/
  models/cache.json
  runs/index.json
  runs/<run_id>/run.json
  runs/<run_id>/results.jsonl
  runs/<run_id>/events.jsonl
```

Aturan:
- Setiap dokumen membawa `schema_version`.
- `results.jsonl` dan `events.jsonl` append-only: hasil yang sudah selesai
  tidak hilang bila proses berhenti.
- `run.json`, `index.json`, dan cache model ditulis atomik (temp file + fsync +
  `os.replace`).
- `index.json` dapat dibangun ulang dari direktori run bila rusak.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from app.config import Settings
from app.schemas import SCHEMA_VERSION


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    """Tulis JSON secara atomik: temp file -> fsync -> os.replace.

    Pembaca tidak akan pernah melihat file setengah tertulis. Membuat parent
    directory bila belum ada.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2, sort_keys=False)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        # Bersihkan temp file bila gagal sebelum replace.
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def read_json(path: Path, default: Any = None) -> Any:
    """Baca JSON; kembalikan `default` bila file tidak ada atau rusak."""
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return default


def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    """Append satu record JSONL dan flush ke disk.

    Append-only: record yang sudah ditulis tidak pernah ditimpa.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def iter_jsonl(path: Path):
    """Iterasi record JSONL; baris rusak dilewati (toleran crash parsial)."""
    path = Path(path)
    if not path.exists():
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


class Store:
    """Akses penyimpanan ModelBench di bawah `DATA_DIR`.

    TODO(tahap 4): implementasi run/index/results/events dan recovery.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self.root: Path = settings.data_path

    # ── Path helper ───────────────────────────────────────────────────────
    @property
    def runs_root(self) -> Path:
        return self.root / "runs"

    @property
    def models_cache_path(self) -> Path:
        return self.root / "models" / "cache.json"

    @property
    def index_path(self) -> Path:
        return self.runs_root / "index.json"

    def run_dir(self, run_id: str) -> Path:
        from app.security import resolve_run_dir

        return resolve_run_dir(self._settings, run_id)

    def run_path(self, run_id: str) -> Path:
        return self.run_dir(run_id) / "run.json"

    def results_path(self, run_id: str) -> Path:
        return self.run_dir(run_id) / "results.jsonl"

    def events_path(self, run_id: str) -> Path:
        return self.run_dir(run_id) / "events.jsonl"

    # ── Bootstrap ─────────────────────────────────────────────────────────
    def ensure_layout(self) -> None:
        """Pastikan direktori dasar ada."""
        (self.root / "models").mkdir(parents=True, exist_ok=True)
        self.runs_root.mkdir(parents=True, exist_ok=True)

    # ── Model cache ───────────────────────────────────────────────────────
    def load_models_cache(self) -> dict[str, Any] | None:
        """Cache model terakhir, atau `None`. Cache menyimpan `fetched_at`."""
        return read_json(self.models_cache_path)

    def save_models_cache(self, models: list[dict[str, Any]], fetched_at: str) -> None:
        atomic_write_json(
            self.models_cache_path,
            {
                "schema_version": SCHEMA_VERSION,
                "fetched_at": fetched_at,
                "models": models,
            },
        )

    # ── Run artifacts ─────────────────────────────────────────────────────
    def load_index(self) -> dict[str, Any]:
        """Baca `index.json`; bila rusak, bangun ulang dari direktori run."""
        data = read_json(self.index_path)
        if isinstance(data, dict) and isinstance(data.get("runs"), list):
            return data
        return self.rebuild_index()

    def rebuild_index(self) -> dict[str, Any]:
        """Bangun ulang index dari `runs/<run_id>/run.json` yang ada."""
        runs: list[dict[str, Any]] = []
        if self.runs_root.exists():
            for child in sorted(self.runs_root.iterdir()):
                if not child.is_dir():
                    continue
                summary = read_json(child / "run.json")
                if isinstance(summary, dict) and summary.get("run_id"):
                    runs.append(summary)
        return {"schema_version": SCHEMA_VERSION, "runs": runs}

    def save_run(self, run_doc: dict[str, Any]) -> None:
        run_id = run_doc["run_id"]
        self.run_dir(run_id).mkdir(parents=True, exist_ok=True)
        atomic_write_json(self.run_path(run_id), run_doc)

    def load_run(self, run_id: str) -> dict[str, Any] | None:
        return read_json(self.run_path(run_id))

    def append_result(self, run_id: str, row: dict[str, Any]) -> None:
        append_jsonl(self.results_path(run_id), row)

    def append_event(self, run_id: str, event: dict[str, Any]) -> None:
        append_jsonl(self.events_path(run_id), event)

    def iter_results(self, run_id: str):
        return iter_jsonl(self.results_path(run_id))

    def iter_events(self, run_id: str):
        return iter_jsonl(self.events_path(run_id))

    def delete_run(self, run_id: str) -> None:
        """Hapus seluruh direktori run (setelah validasi UUID)."""
        import shutil

        path = self.run_dir(run_id)
        if path.exists():
            shutil.rmtree(path)

    def recover_orphans(self) -> list[str]:
        """TODO(tahap 5): run `running` tanpa task aktif -> `interrupted`.

        Mengembalikan daftar `run_id` yang diubah.
        """
        return []
