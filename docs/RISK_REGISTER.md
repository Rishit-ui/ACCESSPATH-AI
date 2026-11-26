# Risk register

| Risk | Impact | Mitigation | Status |
| --- | --- | --- | --- |
| Python runtime unavailable | Blocks backend and AI execution | Install/configure a supported Python runtime before Phase 2 | Open |
| No Postgres/PostGIS service yet | Blocks persistence and GIS tests | Supply Docker Compose in Phase 2 and verify migrations | Open |
| OSM data can be incomplete | Unsafe accessibility inference | Preserve unknowns, provenance and freshness; never infer safety from absence | Open |
| Model availability/licensing | Incorrect or non-compliant AI claims | Document dataset/model review and expose only evaluated classes | Open |
| Image privacy | Sensitive media exposure | Validate uploads, restrict access, and support deletion/blurring | Open |
| Routing may be disconnected | No route may exist | Return explicit no-suitable-route outcomes and warnings | Open |
