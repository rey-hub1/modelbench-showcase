"""Pengamanan: redaksi secret, URL guard, dan validasi path run.

Modul ini murni (tanpa I/O jaringan) agar mudah diuji. Dipakai sebelum menulis
error body ke disk/log dan sebelum menyentuh filesystem dengan `run_id`.
"""

from __future__ import annotations

import re
import uuid

from app.config import Settings

# Panjang maksimum pesan error yang disimpan (setelah redaksi).
MAX_ERROR_MESSAGE_LEN = 500

# Pola secret yang harus dihilangkan dari body error / log.
_REDACTION_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    # Authorization: Bearer <token> / Bearer <token>
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-+/=]+"), "Bearer [REDACTED]"),
    # Header Authorization utuh
    (re.compile(r"(?i)\bauthorization\s*[:=]\s*\S+"), "authorization: [REDACTED]"),
    # api_key / apikey / x-api-key / token / secret dalam bentuk key=value atau JSON
    (
        re.compile(
            r"(?i)\b(api[_-]?key|x-api-key|access[_-]?token|refresh[_-]?token|"
            r"client[_-]?secret|secret|password|passwd|pwd)\b"
            r"(\s*[\"']?\s*[:=]\s*[\"']?)([^\s\"',}]+)"
        ),
        r"\1\2[REDACTED]",
    ),
    # sk-... / sk-ant-... gaya provider umum
    (re.compile(r"\bsk-[A-Za-z0-9._\-]{8,}\b"), "[REDACTED_KEY]"),
)


def redact_secrets(text: str | None, *, max_len: int = MAX_ERROR_MESSAGE_LEN) -> str | None:
    """Redaksi token/API key lalu batasi panjang pesan.

    Idempoten dan aman untuk dipanggil berulang. `None` tetap `None`.
    """
    if text is None:
        return None
    redacted = text
    for pattern, replacement in _REDACTION_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    redacted = redacted.strip()
    if len(redacted) > max_len:
        redacted = redacted[:max_len] + "…"
    return redacted


def is_uuid(value: str) -> bool:
    """True bila `value` adalah UUID valid (dipakai untuk `run_id`)."""
    try:
        uuid.UUID(value)
    except (ValueError, AttributeError, TypeError):
        return False
    return True


def assert_safe_run_id(run_id: str) -> str:
    """Validasi `run_id` sebagai UUID sebelum menyentuh filesystem.

    Mencegah path traversal (`../`, absolut, atau nama aneh). Raise ValueError
    bila tidak valid.
    """
    if not isinstance(run_id, str) or not is_uuid(run_id):
        raise ValueError("run_id harus berupa UUID valid")
    return run_id


def resolve_run_dir(settings: Settings, run_id: str):
    """Path direktori run yang sudah tervalidasi dan berada di dalam DATA_DIR."""
    from pathlib import Path

    safe_id = assert_safe_run_id(run_id)
    runs_root = (settings.data_path / "runs").resolve()
    candidate = (runs_root / safe_id).resolve()
    # Pertahanan berlapis: pastikan hasil resolve tetap di dalam runs_root.
    if runs_root != candidate and runs_root not in candidate.parents:
        raise ValueError("path run di luar DATA_DIR")
    return candidate


def csv_safe_cell(value: object) -> str:
    """Lindungi sel CSV dari formula injection (Excel/Sheets).

    Sel yang diawali `=`, `+`, `-`, `@`, tab, atau CR diberi prefix apostrof.
    """
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text
