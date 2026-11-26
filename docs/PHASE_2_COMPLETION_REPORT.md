# Phase 2 report — Backend, database & authentication

**Status: BLOCKED (infrastructure verification)**

## Implemented independently

- Versioned FastAPI app and health endpoint with a degraded database response.
- Registration, login, authenticated current-user retrieval, and logout token invalidation.
- Argon2 password hashing, signed JWT expiry, signature validation, and server-side role dependency primitives.
- ORM models, Alembic initial migration, PostGIS Compose configuration, and audit events for registration/login/logout.
- Configurable login throttling: IP window plus HMAC-derived account failure window, `429`/`Retry-After`, trusted-proxy handling, Redis-backed production store, and local-memory development mode.
- Environment placeholders only; no secrets committed.

## Test evidence

`backend/.venv/Scripts/python.exe -m pytest backend/tests -q`: **17 passed** (isolated/mocked security tests, not database integration tests).

The tests verify Argon2 password hashing/verification, JWT subject/expiry, expired/tampered/malformed token rejection, token-version mismatch, logout token reuse rejection, server-side role denial, registration schema privilege-escalation resistance, production-secret validation, audit redaction, allowed/blocked IP attempts, account failure throttling, `429`/`Retry-After`, restriction expiry, concurrent memory-store updates, account-enumeration-resistant responses, store failure behavior, and the local-memory multi-worker limitation. Python source compilation also passed.

## Security hardening audit

| Classification | Finding | Resolution/status |
| --- | --- | --- |
| High | Production accepted placeholder or weak JWT secrets. | Fixed: production configuration rejects placeholders and secrets shorter than 32 characters. |
| Medium | `PUBLIC` was absent from the declared role set. | Fixed: added to the enum and initial migration. Registration still assigns only `CONTRIBUTOR`; its schema accepts no role field. |
| Medium | Login failures were not audited for known users. | Fixed: known-user failed attempts create credential-free audit events. Unknown emails remain unlogged to avoid creating a user-enumeration record. |
| Medium | Audit metadata had no central secret redaction. | Fixed: credential-shaped metadata values are redacted before persistence. |
| Medium | No rate limiter was implemented. | Fixed: login uses dual keyed throttling; production requires Redis. Redis service availability has not been integration-tested because Docker is unavailable. |
| Low | Role dependency exists but no privileged business endpoint exists yet to exercise it end-to-end. | Covered by isolated dependency test; database-backed authorization remains blocked. |
| Informational | CSRF middleware is absent. | Acceptable for current bearer-header authentication; reassess if cookie authentication is introduced. |

## Blocked verification

Infrastructure integration inspection on 26 November 2026 (IST) confirmed the Compose definition contains a PostGIS PostgreSQL 16 service (`postgis/postgis:16-3.4`) with a persistent `accesspath_postgres` volume and `pg_isready` health check, plus Redis 7.4 with a persistent `accesspath_redis` volume and `redis-cli ping` health check. Compose supplies its default network. No backend container service is presently defined; the backend is designed to run from the local Python environment.

Docker could not connect to `npipe:////./pipe/dockerDesktopLinuxEngine` and returned `permission denied`. Therefore no services were started or altered, no volumes were reset, no PostgreSQL/PostGIS or Redis connectivity was verified, no migration was executed, and no claim is made for schema, PostGIS version, persistence, FK/index enforcement, Redis expiry/atomicity, multi-worker sharing, registration/login persistence, or restart behavior.

This is an external infrastructure blocker, not a passing or failing database test.

## Remaining work

Restore Docker Desktop engine access for the current user, then start the dedicated services without deleting volumes. Configure `backend/.env` from the example with a real secret and `RATE_LIMIT_STORE=redis` / a Redis URL, run `alembic upgrade head` from `backend`, then execute PostgreSQL/PostGIS, Redis, multi-worker, persistence, and full authentication integration tests.
