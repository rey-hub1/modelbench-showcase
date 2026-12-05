"""Konfigurasi aplikasi dan validasi base URL 9router.

Default aman: hanya menerima loopback. Akses remote harus diaktifkan eksplisit
lewat `ALLOW_REMOTE_ROUTER=true`. API key tidak pernah diekspos ke UI atau log.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Host loopback yang diterima tanpa flag eksplisit.
_LOOPBACK_HOSTS = {"127.0.0.1", "::1", "localhost"}

# `.env` berada di root proyek (sebelah `.env.example`), bukan relatif ke CWD.
# Path absolut agar `uvicorn` dari backend/ dan `start.command` membaca file yang
# sama seperti yang diinstruksikan README.
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = str(_PROJECT_ROOT / ".env")


class Settings(BaseSettings):
    """Settings dari environment / `.env`."""

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ── 9router ───────────────────────────────────────────────────────────
    router_base_url: str = "http://127.0.0.1:20128/v1"
    router_api_key: str = ""
    allow_remote_router: bool = False

    # ── Aplikasi ──────────────────────────────────────────────────────────
    app_host: str = "127.0.0.1"
    app_port: int = 8077
    app_version: str = "0.1.0"
    data_dir: str = "../data"
    log_level: str = "INFO"

    # ── Default benchmark ─────────────────────────────────────────────────
    default_model: str = "main1"
    default_concurrency: int = 1
    default_repetitions: int = 3
    default_warmup_runs: int = 1
    default_max_tokens: int = 512
    default_stream: bool = True
    default_seed: int = 20240101

    # ── Timeout & retry (detik) ───────────────────────────────────────────
    connect_timeout_s: float = 10.0
    ttft_timeout_s: float = 60.0
    total_timeout_s: float = 300.0
    max_retries: int = 2
    retry_backoff_base_s: float = 0.5
    retry_backoff_max_s: float = 8.0

    # ── Concurrency ───────────────────────────────────────────────────────
    max_concurrency: int = 8
    max_concurrency_per_model: int = 2

    # ── CORS ──────────────────────────────────────────────────────────────
    cors_origins: str = "http://127.0.0.1:5173,http://localhost:5173"

    @field_validator("router_base_url")
    @classmethod
    def _validate_router_base_url(cls, value: str) -> str:
        value = value.strip().rstrip("/")
        parsed = urlparse(value)
        if parsed.scheme not in ("http", "https"):
            raise ValueError("ROUTER_BASE_URL harus http atau https")
        if not parsed.hostname:
            raise ValueError("ROUTER_BASE_URL harus memiliki host")
        return value

    @property
    def router_host(self) -> str:
        return urlparse(self.router_base_url).hostname or ""

    @property
    def router_is_loopback(self) -> bool:
        return self.router_host in _LOOPBACK_HOSTS

    def assert_router_allowed(self) -> None:
        """Tolak base URL non-loopback kecuali diizinkan eksplisit."""
        if not self.router_is_loopback and not self.allow_remote_router:
            raise ValueError(
                "ROUTER_BASE_URL bukan loopback; set ALLOW_REMOTE_ROUTER=true "
                "untuk mengizinkan akses remote secara eksplisit"
            )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def data_path(self) -> Path:
        """Path data absolut, relatif terhadap backend/ bila relatif."""
        p = Path(self.data_dir)
        if not p.is_absolute():
            p = (Path(__file__).resolve().parent.parent / p).resolve()
        return p

    def redacted(self) -> dict:
        """Snapshot settings aman untuk log/health (tanpa API key)."""
        return {
            "router_base_url": self.router_base_url,
            "router_is_loopback": self.router_is_loopback,
            "allow_remote_router": self.allow_remote_router,
            "app_host": self.app_host,
            "app_port": self.app_port,
            "app_version": self.app_version,
            "default_model": self.default_model,
            "default_concurrency": self.default_concurrency,
            "default_repetitions": self.default_repetitions,
            "default_warmup_runs": self.default_warmup_runs,
            "max_concurrency": self.max_concurrency,
            "max_concurrency_per_model": self.max_concurrency_per_model,
            "log_level": self.log_level,
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
