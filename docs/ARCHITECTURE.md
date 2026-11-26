# Architecture

AccessPath AI is a modular monolith with independently testable frontend and backend modules.

```text
Next.js App Router client
  ├─ public marketing and accessible application shell
  ├─ query/provider boundary
  └─ typed API client (Phase 2)
          │ HTTPS /api/v1
FastAPI application
  ├─ auth and authorization
  ├─ profiles, reports, places, map, routes and civic analytics
  ├─ scoring and routing services
  └─ vision job orchestration
          │
PostgreSQL + PostGIS ── media storage ── background worker / AI inference
```

## Boundaries

- UI never determines authorization; it only reflects server-provided capabilities.
- All persisted facts carry provenance, freshness, verification status, and confidence where applicable.
- AI predictions remain distinct from human-verified observations.
- The first release uses a configurable pilot-area importer; it never implies city-wide coverage.

## Current state

Phase 1 provides the frontend shell and intentional backend-unavailable states. No map, route, report, analytics, authentication, or AI result is fabricated in the browser.
