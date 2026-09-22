# PostgreSQL verification — 2026-09-22

## Result

The production **backend/database** Docker configuration was built and executed,
not merely inspected. Final repeat-run result: **32 tests passed in 21.923 seconds**;
the verification workflow exited with code **0**.
The dedicated Gunicorn container also passed its live readiness check after
static collection. This is not approval to deploy the entire application.

Environment:

- PostgreSQL **15.19**, Linux Alpine image; Python 3.11 and Django **5.2.17**.
- `DJANGO_SETTINGS_MODULE=config.settings.production`, `DEBUG=False`.
- Real Redis 7 service, including production throttling/cache configuration.
- Actual database session reported **TLSv1.3**, with `sslmode=verify-full`.
- Database role `sigai_verify`: **not superuser, no CREATEDB, no CREATEROLE**.
- Dedicated Compose project `itsm-pgverify`, databases `sigai_verify` and
  `test_sigai_verify`; no SQLite data was transferred or modified.
- PostgreSQL and Redis have **no published host ports**, confirmed by inspect.
- Backend readiness: `http://127.0.0.1:18000/healthz/` returned `{"status":"ready"}`.

## Checks actually executed

| Check | Result |
|---|---|
| Fresh production database migrations | 43 applied successfully |
| Fresh test database migrations | Applied successfully as the restricted application role |
| Repeat migrations / `migrate --check` | No pending migrations |
| `makemigrations --check --dry-run` | No changes detected |
| `check --deploy` | No issues |
| Existing authentication tests | 2 passed |
| Existing authentication security tests | 8 passed |
| Existing asset lifecycle tests | 3 passed |
| Existing asset security tests | 5 passed |
| Existing audit security tests | 2 passed |
| Existing headers/JWT rotation tests | 3 passed |
| New PostgreSQL/API acceptance tests | 9 passed |
| Static collection | 154 copied, 444 post-processed |
| Live Gunicorn readiness | Healthy; database and cache reachable |
| Runtime secret isolation | Local `.env`/`.venv` absent; PostgreSQL private key unreadable by backend |

Acceptance coverage includes JWT-authenticated asset creation, listing, retrieval,
update and deletion; duplicate-serial validation; JSON audit queries; sequential
assignment/reassignment/return; explicit and invalid return dates; encrypted
license round trips; MFA after a database round trip; logout/refresh rejection;
database TLS and role privileges; HTTP redirect and readiness behavior.

The existing security tests cover account lockout, privilege injection through
public registration, direction isolation, attachment access/upload restrictions,
audit access, response headers, and refresh rotation/replay rejection.

Existing HTTP-oriented tests run through `config.postgres_runner.PostgreSQLRunner`:
clients send HTTPS and the dedicated Redis is cleared between cases. Production
permissions, TLS, middleware, password hashing and throttles remain enabled.
Existing lockout tests retain their original IP-throttle mock to isolate the
account-level mechanism. API tests use Django/DRF's test client against the real
database; the separate readiness request exercises the live Gunicorn server.

## Issues found and addressed

1. **TLS mismatch:** production Django required SSL but the PostgreSQL image had
   no server certificate/configuration. Added a PostgreSQL image that provisions
   a persistent internal certificate and enables TLS, plus backend certificate
   trust and hostname verification. PostgreSQL version remains on major 15.
2. **Excessive database privileges:** `POSTGRES_USER` was the same account used
   by Django, making the application a cluster superuser on fresh initialization.
   Fresh volumes now create separate administrator and application-owner roles.
3. **Redis startup failure:** actual container startup failed with
   `setpriv: setresuid failed: Operation not permitted` because all capabilities
   were removed while its entrypoint attempted to switch users. Redis now starts
   directly as its unprivileged user.
4. **Redis health check:** its password variable was referenced inside the
   container without being provided there. Added the required environment value.
5. **Backend health check:** plain HTTP `/` conflicted with production HTTPS
   redirects/host validation. Added a minimal `/healthz/` readiness route and
   loopback host allowance; business routes still require HTTPS.
6. **Assignment return bug:** the first run had **30 passing tests and one error**.
   An explicit ISO return date reached the service as a string, causing a
   `TypeError` when compared with a `datetime.date`. The endpoint now validates
   it with DRF's `DateField`. The first fix rerun exposed a missing `serializers`
   import, which was corrected. Final valid/invalid-date regressions pass.
   This was a backend bug, **not a PostgreSQL-specific incompatibility**.
7. **Build context:** added a tracked backend `.dockerignore` to exclude local
   secrets, virtual environments, SQLite files, media and logs. Shell scripts
   have LF line endings enforced for Windows checkouts.

No PostgreSQL-specific schema or query incompatibility was observed in the
tested paths. No email/notification source, settings, templates or services were
changed. Existing notification-table migrations were applied as dependencies;
notification behavior was not tested or modified.

## Repeat the verification

From `ITSM-hardened/`, with Docker running:

```bash
python scripts/verify_postgresql.py
```

The script creates random local secrets in the gitignored `.env.postgres.local`
and retains its dedicated volumes for repeat runs. It never grants the app role
CREATEDB: the administrator pre-creates the test database and the test runner
uses `--keepdb`. Detailed output from this session is in the local, gitignored
`postgres-verification.log`.

Production setup and existing-volume considerations are documented in
[PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md). Use
`.env.production.example` for the real deployment environment, not the verifier's
credentials. The verified containers have intentionally been left running.

## Remaining limits

- The previously started frontend/local development backend still use SQLite.
  This task prepared and validated a **separate production-settings Docker
  backend**; it did not switch the frontend or migrate existing SQLite data.
- Existing PostgreSQL volumes require a planned role/ownership/password upgrade.
  Initialization scripts only run on empty volumes. Do not delete real volumes.
- Internal certificates expire after 365 days and require monitored renewal.
  External HTTPS/reverse-proxy deployment is still an operator task.
- Assignment concurrency and failure atomicity remain open concerns in
  `assets/services.py`; this run verifies sequential lifecycle behavior, not
  simultaneous writes or injected transaction failures.
- No load, backup/restore, browser, frontend production build, or notification
  tests were performed. The known frontend Node 18 Docker build mismatch remains
  outside this database-focused change.
- The unfinished domain-driven modules are not certified by these tests. The
  schema checks cover models registered in the production Django app registry.
