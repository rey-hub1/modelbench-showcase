"""Uji kontrak fondasi: redaksi secret, guard path/UUID, CSV-safe, statistik.

Uji ini tidak menyentuh jaringan maupun provider berbayar.
"""

from __future__ import annotations

import pytest

from app.config import Settings
from app.metrics import compute_stats_block, compute_tps_from_phase, percentile
from app.schemas import (
    DEFAULT_MODEL,
    RETRYABLE_STATUSES,
    ResultStatus,
    RunConfig,
    SCHEMA_VERSION,
)
from app.security import (
    assert_safe_run_id,
    csv_safe_cell,
    is_uuid,
    redact_secrets,
    resolve_run_dir,
)

RUN_ID = "3f2504e0-4f89-11d3-9a0c-0305e82c3301"


def make_settings(**overrides):
    """Settings hermetis: abaikan `.env` pengembang agar tes deterministik."""
    return Settings(_env_file=None, **overrides)


# ── Config ────────────────────────────────────────────────────────────────


def test_default_router_is_local_9router():
    s = make_settings()
    assert s.router_base_url == "http://127.0.0.1:20128/v1"
    assert s.router_is_loopback is True
    s.assert_router_allowed()  # tidak raise


def test_default_model_is_main1_combo():
    assert DEFAULT_MODEL == "main1"
    assert RunConfig().models == ["main1"]


def test_remote_router_requires_explicit_flag():
    s = make_settings(router_base_url="http://10.0.0.5:20128/v1")
    with pytest.raises(ValueError):
        s.assert_router_allowed()
    s2 = make_settings(router_base_url="http://10.0.0.5:20128/v1", allow_remote_router=True)
    s2.assert_router_allowed()


def test_redacted_settings_never_exposes_api_key():
    s = make_settings(router_api_key="sk-secret-value")
    assert "sk-secret-value" not in str(s.redacted())


def test_reasoning_compatible_defaults_have_no_temperature():
    cfg = RunConfig()
    assert cfg.temperature is None
    assert cfg.concurrency == 1
    assert cfg.warmup_runs == 1
    assert cfg.repetitions == 3
    assert cfg.stream is True


# ── Security ──────────────────────────────────────────────────────────────


def test_redact_bearer_and_api_key():
    out = redact_secrets("Authorization: Bearer abc123.token-xyz failed; api_key=sk-abcdef123456")
    assert "abc123" not in out
    assert "sk-abcdef123456" not in out
    assert "[REDACTED]" in out


def test_redact_limits_length():
    out = redact_secrets("x" * 5000)
    assert len(out) <= 501


def test_uuid_guard_and_path_traversal():
    assert is_uuid(RUN_ID)
    assert not is_uuid("../../etc/passwd")
    with pytest.raises(ValueError):
        assert_safe_run_id("../evil")
    assert_safe_run_id(RUN_ID)


def test_resolve_run_dir_stays_inside_data_dir(tmp_path):
    s = make_settings(data_dir=str(tmp_path))
    resolved = resolve_run_dir(s, RUN_ID)
    assert str(resolved).startswith(str((tmp_path / "runs").resolve()))


def test_csv_formula_injection_is_neutralised():
    assert csv_safe_cell("=cmd|' /C calc'!A0").startswith("'")
    assert csv_safe_cell("+1+1").startswith("'")
    assert csv_safe_cell("plain") == "plain"


# ── Metrics ───────────────────────────────────────────────────────────────


def test_percentile_matches_linear_interpolation():
    assert percentile([], 50) is None
    assert percentile([5], 90) == 5.0
    assert percentile([1, 2, 3, 4], 50) == 2.5
    assert percentile([1, 2, 3, 4], 90) == pytest.approx(3.7)


def test_stats_block_shape():
    block = compute_stats_block([10, 20, 30])
    assert block.count == 3
    assert block.min == 10 and block.max == 30
    assert block.p50 == 20
    assert block.p90 is not None and block.p95 is not None


def test_tps_computed_from_post_ttft_phase():
    assert compute_tps_from_phase(100, 100.0, 1100.0) == 100.0
    assert compute_tps_from_phase(None, 100.0, 1100.0) is None
    assert compute_tps_from_phase(100, 1100.0, 1100.0) is None


# ── Contract enums ────────────────────────────────────────────────────────


def test_result_statuses_and_retryable_set():
    assert ResultStatus.OK.value == "ok"
    assert ResultStatus.TIMEOUT_TTFT.value == "timeout_ttft"
    assert ResultStatus.HTTP_4XX not in RETRYABLE_STATUSES
    assert ResultStatus.RATE_LIMITED in RETRYABLE_STATUSES
    assert ResultStatus.HTTP_5XX in RETRYABLE_STATUSES
    assert ResultStatus.CONNECT_ERROR in RETRYABLE_STATUSES


def test_schema_version_present():
    assert SCHEMA_VERSION == 1
