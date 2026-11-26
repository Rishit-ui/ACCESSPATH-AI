# Database schema — Phase 2

Migration `20261126_0001` enables PostGIS and creates:

- `users`: UUID, unique email, Argon2 password hash, active flag, token version, creation time.
- `user_roles`: user-to-role assignments with foreign key cascade.
- `mobility_profiles`: one profile per user.
- `barrier_reports`: persistent report lifecycle data and provenance.
- `audit_logs`: security-relevant actions without passwords or raw tokens.

Database execution, foreign-key enforcement, indexes, and PostGIS availability remain unverified because the Docker engine is unavailable.
