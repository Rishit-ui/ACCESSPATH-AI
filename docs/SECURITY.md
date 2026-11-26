# Security

Phase 2 uses Argon2 password hashes via `pwdlib`, short-lived signed JWTs, signature/expiry validation, and token-version invalidation on logout. Each protected request compares the token version with the current persisted user value. JWT secrets and database URLs are environment-only values; examples contain placeholders only. Backend authorization is enforced through dependencies, not frontend navigation.

Bearer tokens are sent in the `Authorization` header rather than cookies, so CSRF protection is not applicable to the present authentication flow. CORS permits explicit configured origins only and does not enable credentials. Authentication endpoints should be rate-limited at the reverse proxy/application boundary before public exposure. Until this is configured, the service must remain a local development service.

Audit events intentionally exclude passwords and raw tokens; audit metadata is redacted for credential-shaped keys. Production startup rejects placeholder or shorter-than-32-character JWT secrets, wildcard CORS origins, and any rate-limit configuration other than a Redis URL. PostGIS/database security verification is blocked until Docker Desktop is running.

## Login rate limiting

`POST /api/v1/auth/login` uses both an IP window and an HMAC-derived normalized-email failure window. It returns `429` with `Retry-After` when either window is exhausted. The account key is derived from the configured secret and never stores the raw email; registered and unknown addresses receive the same throttling response. `X-Forwarded-For` is considered only from explicitly configured `TRUSTED_PROXY_IPS`.

Local development may use `RATE_LIMIT_STORE=memory`. It is lock-protected only within one process, does not survive restarts, and is deliberately unsuitable for multi-worker or multi-instance deployments. Production startup requires `RATE_LIMIT_STORE=redis` with `RATE_LIMIT_REDIS_URL`; the free Redis container in `docker-compose.yml` supports local shared-store testing. Store failures fail closed for login with a generic `503` and `Retry-After`, rather than allowing unthrottled authentication.

Redis shared-state behavior, expiry, and multi-worker operation remain unverified because Docker’s Windows Linux-engine pipe is inaccessible to the current user (`permission denied`).
