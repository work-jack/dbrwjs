"""
Crawling pipeline configuration.

Imports API keys from the central app config (app.config.Settings)
and defines rate-limit and retry settings per data source.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RateLimitConfig:
    """Rate limit configuration for a single source."""

    requests_per_second: float
    burst: int = 1


@dataclass(frozen=True)
class RetryConfig:
    """Retry configuration for HTTP requests."""

    max_retries: int = 3
    backoff_base: float = 1.0  # seconds
    backoff_factor: float = 2.0
    retry_status_codes: tuple[int, ...] = (429, 500, 502, 503, 504)


# ── Lazy settings accessor ──────────────────────────────────────────

def _get_settings():
    from app.config import settings
    return settings


# ── API Keys (delegated to app.config.settings) ─────────────────────

def get_data_go_kr_api_key() -> str:
    key = _get_settings().DATA_GO_KR_API_KEY
    if not key:
        raise EnvironmentError("DATA_GO_KR_API_KEY is not set")
    return key


def get_kakao_rest_api_key() -> str:
    key = _get_settings().KAKAO_REST_API_KEY
    if not key:
        raise EnvironmentError("KAKAO_REST_API_KEY is not set")
    return key


def get_naver_client_id() -> str:
    key = _get_settings().NAVER_CLIENT_ID
    if not key:
        raise EnvironmentError("NAVER_CLIENT_ID is not set")
    return key


def get_naver_client_secret() -> str:
    key = _get_settings().NAVER_CLIENT_SECRET
    if not key:
        raise EnvironmentError("NAVER_CLIENT_SECRET is not set")
    return key


def get_database_url() -> str:
    """Get the crawling database URL from central config."""
    return _get_settings().CRAWL_DATABASE_URL


# ── Per-source rate limits ────────────────────────────────────────────

RATE_LIMITS: dict[str, RateLimitConfig] = {
    "data_go_kr": RateLimitConfig(requests_per_second=10.0, burst=5),
    "kakao_map": RateLimitConfig(requests_per_second=10.0, burst=5),
    "naver_map": RateLimitConfig(requests_per_second=10.0, burst=5),
    "hakwonnara": RateLimitConfig(requests_per_second=2.0, burst=1),
}

# ── Default retry config ─────────────────────────────────────────────

DEFAULT_RETRY = RetryConfig(
    max_retries=3,
    backoff_base=1.0,
    backoff_factor=2.0,
)

# ── Database (backward-compatible module-level access) ────────────────
# Prefer get_database_url() for runtime access.

DATABASE_URL = "postgresql://yukjeon:yukjeon_dev@localhost:5434/yukjeon"
