import os
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://invalid:invalid@localhost:5432/invalid")
os.environ.setdefault("JWT_SECRET", "test-only-secret-not-for-production")
from concurrent.futures import ThreadPoolExecutor
from time import sleep
import pytest
from fastapi import HTTPException
from app.config import Settings
from app.rate_limit import LoginRateLimiter, MemoryStore, RateLimitStoreError


def limiter(*, ip_limit=20, account_limit=5, window=60, store=None):
    settings = Settings(database_url="postgresql://example", jwt_secret="test-only-secret-not-for-production", login_ip_limit=ip_limit, login_account_failure_limit=account_limit, login_window_seconds=window)
    return LoginRateLimiter(store or MemoryStore(), settings)


def test_login_requests_within_ip_limit_are_allowed():
    service = limiter(ip_limit=3)
    for _ in range(3): service.check_ip("203.0.113.9")


def test_repeated_failed_attempts_get_account_429_and_retry_after():
    service = limiter(account_limit=2)
    service.check_account("person@example.com"); service.record_failure("person@example.com")
    service.check_account("person@example.com"); service.record_failure("person@example.com")
    with pytest.raises(HTTPException) as error: service.check_account("person@example.com")
    assert error.value.status_code == 429
    assert int(error.value.headers["Retry-After"]) > 0


def test_ip_limit_returns_429_and_retry_after():
    service = limiter(ip_limit=1)
    service.check_ip("203.0.113.10")
    with pytest.raises(HTTPException) as error: service.check_ip("203.0.113.10")
    assert error.value.status_code == 429
    assert int(error.value.headers["Retry-After"]) > 0


def test_login_is_allowed_after_window_expiration():
    service = limiter(account_limit=1, window=1)
    service.record_failure("person@example.com")
    with pytest.raises(HTTPException): service.check_account("person@example.com")
    sleep(1.1)
    service.check_account("person@example.com")


def test_concurrent_requests_are_counted_atomically():
    service = limiter(ip_limit=200)
    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(lambda _: service.check_ip("203.0.113.11"), range(100)))
    count, _ = service.store.read(service._ip_key("203.0.113.11"))
    assert count == 100


def test_existing_and_nonexistent_account_keys_have_identical_throttle_response():
    service = limiter(account_limit=1)
    for email in ("registered@example.com", "unknown@example.com"):
        service.record_failure(email)
        with pytest.raises(HTTPException) as error: service.check_account(email)
        assert error.value.status_code == 429
        assert error.value.detail == "Too many login attempts. Please try again later."


class FailingStore:
    def increment(self, *_): raise RateLimitStoreError("offline")
    def read(self, *_): raise RateLimitStoreError("offline")
    def delete(self, *_): raise RateLimitStoreError("offline")


def test_rate_limit_store_failures_fail_closed_without_leaking_store_details():
    service = limiter(store=FailingStore())
    with pytest.raises(HTTPException) as error: service.check_ip("203.0.113.12")
    assert error.value.status_code == 503
    assert error.value.headers["Retry-After"] == "60"
    assert "offline" not in error.value.detail


def test_memory_stores_are_not_shared_between_workers():
    first, second = limiter(ip_limit=1), limiter(ip_limit=1)
    first.check_ip("203.0.113.13")
    second.check_ip("203.0.113.13")
    with pytest.raises(HTTPException): first.check_ip("203.0.113.13")
