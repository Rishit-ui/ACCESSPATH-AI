# API reference — Phase 2

Base path: `/api/v1`

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/auth/register` | Creates a contributor account; passwords are never returned. |
| POST | `/auth/login` | Validates credentials and returns a short-lived bearer token. |
| POST | `/auth/logout` | Invalidates existing tokens for the authenticated account. |
| GET | `/auth/me` | Returns the current authenticated user and server-side roles. |
| GET | `/health` | Returns `ok` only if the database query succeeds; otherwise `degraded`. |

Errors are HTTP-status based and never include database traces or sensitive token data.
