"""Login throttling. Memory storage is development-only; Redis is required in production."""
import hashlib
import hmac
import threading
import time
from dataclasses import dataclass
from typing import Protocol
from fastapi import HTTPException, Request, status
from redis import Redis
from redis.exceptions import RedisError
from app.config import Settings, get_settings


class RateLimitStoreError(RuntimeError): pass


class Store(Protocol):
    def increment(self, key: str, window: int) -> tuple[int, int]: ...
    def read(self, key: str) -> tuple[int, int]: ...
    def delete(self, key: str) -> None: ...


class MemoryStore:
    def __init__(self): self._items: dict[str, tuple[int, float]] = {}; self._lock = threading.Lock()
    def _current(self, key: str) -> tuple[int, float]:
        count, expires = self._items.get(key, (0, 0.0))
        return (0, 0.0) if expires <= time.monotonic() else (count, expires)
    def increment(self, key: str, window: int) -> tuple[int, int]:
        with self._lock:
            count, expires = self._current(key)
            if not count: expires = time.monotonic() + window
            count += 1; self._items[key] = (count, expires)
            return count, max(1, int(expires - time.monotonic()))
    def read(self, key: str) -> tuple[int, int]:
        with self._lock:
            count, expires = self._current(key)
            return count, max(0, int(expires - time.monotonic())) if count else (0, 0)
    def delete(self, key: str) -> None:
        with self._lock: self._items.pop(key, None)


class RedisStore:
    def __init__(self, url: str): self.client = Redis.from_url(url, decode_responses=True)
    def increment(self, key: str, window: int) -> tuple[int, int]:
        try:
            count, ttl = self.client.eval(
                "local count = redis.call('INCR', KEYS[1]); "
                "if count == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end; "
                "return {count, redis.call('TTL', KEYS[1])}",
                1, key, window,
            )
            return int(count), max(1, int(ttl))
        except RedisError as error: raise RateLimitStoreError("Rate-limit store unavailable") from error
    def read(self, key: str) -> tuple[int, int]:
        try:
            value, ttl = self.client.get(key), self.client.ttl(key)
            return (int(value or 0), max(0, int(ttl)))
        except RedisError as error: raise RateLimitStoreError("Rate-limit store unavailable") from error
    def delete(self, key: str) -> None:
        try: self.client.delete(key)
        except RedisError as error: raise RateLimitStoreError("Rate-limit store unavailable") from error


@dataclass
class LoginRateLimiter:
    store: Store
    settings: Settings
    def _account_key(self, email: str) -> str:
        digest = hmac.new(self.settings.jwt_secret.encode(), email.strip().lower().encode(), hashlib.sha256).hexdigest()
        return f"accesspath:login:account:{digest}"
    def _ip_key(self, ip: str) -> str: return f"accesspath:login:ip:{ip}"
    def _reject(self, retry_after: int) -> None:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many login attempts. Please try again later.", headers={"Retry-After": str(max(1, retry_after))})
    def _store_unavailable(self) -> None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Login is temporarily unavailable. Please try again later.", headers={"Retry-After": "60"})
    def check_ip(self, ip: str) -> None:
        try: count, retry = self.store.increment(self._ip_key(ip), self.settings.login_window_seconds)
        except RateLimitStoreError: self._store_unavailable()
        if count > self.settings.login_ip_limit: self._reject(retry)
    def check_account(self, email: str) -> None:
        try: count, retry = self.store.read(self._account_key(email))
        except RateLimitStoreError: self._store_unavailable()
        if count >= self.settings.login_account_failure_limit: self._reject(retry)
    def record_failure(self, email: str) -> None:
        try: self.store.increment(self._account_key(email), self.settings.login_window_seconds)
        except RateLimitStoreError: self._store_unavailable()
    def clear_failures(self, email: str) -> None:
        try: self.store.delete(self._account_key(email))
        except RateLimitStoreError: self._store_unavailable()


_store: Store | None = None
def get_limiter() -> LoginRateLimiter:
    global _store
    settings = get_settings()
    if _store is None:
        _store = RedisStore(settings.rate_limit_redis_url) if settings.rate_limit_store == "redis" and settings.rate_limit_redis_url else MemoryStore()
    return LoginRateLimiter(_store, settings)


def client_ip(request: Request, settings: Settings) -> str:
    peer = request.client.host if request.client else "unknown"
    trusted = {item.strip() for item in settings.trusted_proxy_ips.split(",") if item.strip()}
    if peer in trusted:
        forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        if forwarded: return forwarded
    return peer
