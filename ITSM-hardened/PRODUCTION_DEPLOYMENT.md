# Production Deployment

This describes what `docker-compose.yml` in this repo does and does
**not** do, and what an operator must configure around it. It is a
deployment guide, not a security guarantee — see `SECURITY.md` for what's
actually implemented and `SECURITY_CHECKLIST.md` for what still needs
independent validation.

## Architecture

```
Internet
   |
   v
Reverse proxy / TLS termination  <-- NOT included in this repo; you must
   |                                  provide this (nginx, Traefik, a
   |                                  cloud load balancer, etc.)
   +---- frontend (nginx, static build) — 127.0.0.1:8080
   +---- backend  (gunicorn)            — 127.0.0.1:8000
              |
              +---- postgres (internal Docker network only, no published port)
              +---- redis    (internal Docker network only, no published port)
```

`docker-compose.yml` binds the backend and frontend containers to
`127.0.0.1` on the host, not `0.0.0.0`. **Nothing in this repository
terminates HTTPS.** You must run a reverse proxy on the host (or in front
of it) that terminates TLS and forwards to these loopback ports. This is a
deliberate choice: TLS certificate management (ACME/Let's Encrypt renewal,
cipher policy, etc.) is an operational concern that varies per environment
and doesn't belong hardcoded into an application's Docker Compose file.

## Required environment variables

Use `.env.production.example` for Docker Compose interpolation.
The backend and frontend `.env` files are for local development and are not
automatically combined by Compose. At minimum, production requires:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django signing key |
| `JWT_SIGNING_KEY` | JWT signing key — **must differ from `SECRET_KEY`** |
| `FERNET_KEY` | Encrypts license keys and MFA/TOTP secrets at rest |
| `DB_PASSWORD` | Application database-owner password (not a cluster superuser) |
| `DB_ADMIN_PASSWORD` | Separate PostgreSQL cluster administrator password |
| `REDIS_PASSWORD` | Redis password (required cache backend for rate limiting/lockout) |
| `ALLOWED_HOSTS` | Django's host allowlist |
| `CORS_ALLOWED_ORIGINS` | Frontend origin(s) allowed to call the API |
| `CSRF_TRUSTED_ORIGINS` | Same origins, for cookie-based requests (e.g. `/admin/`) |
| `VITE_API_URL` | Public URL of the backend API, **baked into the frontend at build time** |
| `TRUSTED_PROXY_COUNT` | See below — defaults to `0` |

**`TRUSTED_PROXY_COUNT`**: controls whether `X-Forwarded-For` /
`X-Forwarded-Proto` are trusted (see `SECURITY.md`). It defaults to `0`
(never trust these headers), which is safe but means, once you put a real
reverse proxy in front, `SECURE_SSL_REDIRECT` will redirect-loop unless you
set this correctly (usually `1`) **and** confirm your reverse proxy
overwrites, never appends to, these headers for client-supplied requests.
Getting this wrong in either direction is a real security or availability
bug — verify it manually after deploying.

## Starting the stack

```bash
cp .env.production.example .env.production.local
# Replace all placeholders before running these commands.
docker compose --env-file .env.production.local build postgres backend
docker compose --env-file .env.production.local up -d --wait postgres redis
docker compose --env-file .env.production.local run --rm backend python manage.py migrate --noinput
docker compose --env-file .env.production.local run --rm backend python manage.py check --deploy
docker compose --env-file .env.production.local run --rm backend python manage.py collectstatic --noinput
docker compose --env-file .env.production.local run --rm backend python manage.py createsuperuser
docker compose --env-file .env.production.local up -d --wait backend
```

These commands prepare the PostgreSQL-backed API. Frontend image/build validation
is separate from the PostgreSQL verification described below. Public HTTPS still
requires the reverse proxy shown above.


Migrations and `collectstatic` are deliberately **not** run automatically
on container start — they're explicit, reviewable deploy steps.

Never run `python manage.py seed_data` against this stack — it wipes all
data and creates a hardcoded-password superuser. It refuses to run at all
when `DEBUG=False` unless you pass `--force`.

## What this repo does NOT do (operator responsibilities)

- **HTTPS/TLS termination and certificate renewal** — reverse proxy, not
  in this repo.
- **Firewall rules** — restrict inbound traffic to 80/443 (reverse proxy)
  only; Postgres/Redis already publish no ports, but the host firewall
  should not open 5432/6379 either.
- **Backups** — Postgres `postgres_data` volume and the `backend_media`
  volume (uploaded attachments) both need a real backup strategy
  (`pg_dump`/WAL archiving + volume snapshotting). Neither is configured
  by this Compose file.
- **Monitoring/alerting** — none included. At minimum, alert on backend
  health-check failures, elevated 401/403/429 rates (possible
  brute-force/DDoS activity — see `audit/signals.py` and
  `config/ddos_middleware.py` logs), and disk usage on the media volume.
- **Log collection** — container logs go to stdout/stderr (gunicorn
  `--access-logfile -` / `--error-logfile -`); ship them to your log
  aggregator of choice. Passwords/JWTs/Fernet keys/TOTP secrets are
  redacted before logging (see `SECURITY.md`), but treat logs as
  sensitive regardless.
- **Secret management** — this repo uses plain environment variables via
  `.env` (excluded from the final artifact/git). For anything beyond a
  single-host deployment, use a real secret manager (Vault, cloud
  provider KMS/secrets service, Docker/Kubernetes secrets) instead of a
  `.env` file on disk.
- **Update/patching procedure** — no automation included. At minimum:
  run `pip-audit` / `npm audit` on a schedule (also wired into CI, see
  `.github/workflows/ci.yml`), rebuild images to pick up base-image
  security patches (`python:3.11-slim`, `node:18-alpine`,
  `nginxinc/nginx-unprivileged`, `postgres:15-alpine`, `redis:7-alpine`)
  periodically even with no application changes, and re-run `pip-audit`/
  `npm audit`/Trivy after any dependency bump before deploying it.

## Incident response basics

- If a leaked/compromised secret is suspected (`SECRET_KEY`,
  `JWT_SIGNING_KEY`, `FERNET_KEY`, `DB_PASSWORD`, `REDIS_PASSWORD`):
  rotate it immediately. Rotating `JWT_SIGNING_KEY` invalidates every
  outstanding access/refresh token (forces re-login for everyone — this is
  the correct behavior for a suspected compromise, not a bug). Rotating
  `FERNET_KEY` requires re-encrypting existing `EncryptedCharField` values
  with the new key first (they will otherwise become unreadable) — there
  is no automated key-rotation tooling in this codebase; this must be
  scripted before rotating in place.
- If account-takeover is suspected for a specific user: force a password
  reset and, if MFA is enabled, regenerate their `mfa_secret` (do not
  assume a leaked password also means a leaked TOTP secret, or vice
  versa — they're independent).
- The account-lockout and DDoS-middleware logs (`audit/signals.py`,
  `config/ddos_middleware.py`) are your first signal for active
  brute-force/credential-stuffing activity — alert on spikes.

## Not covered by this document

- Independent penetration testing — see `SECURITY_CHECKLIST.md`.
- Compliance requirements specific to your organization/jurisdiction (data
  residency, retention policy for audit logs, etc.) — not assessed here.

## PostgreSQL TLS and initialization

The bundled `docker/postgres` image remains on PostgreSQL 15. It generates a
3072-bit self-signed certificate for the internal hostname `postgres` on first
start and persists it in `postgres_tls`. Django uses `sslmode=verify-full` and
trusts that certificate through a read-only volume. The PostgreSQL private key
is mode 0600 and owned by postgres; the unprivileged backend cannot read it.
This verifies the certificate and hostname instead of merely requesting encryption.
See [PostgreSQL SSL documentation](https://www.postgresql.org/docs/15/libpq-ssl.html).

The generated certificate expires after 365 days. Monitor its expiration and
replace the certificate/key together before expiry; restart PostgreSQL and the
backend after renewal. Existing certificates are not silently overwritten.
For managed/external PostgreSQL, supply its hostname and trusted CA path in a
Compose override rather than using the bundled certificate.

On a **fresh** PostgreSQL data volume, `init-app.sh` creates `DB_USER` as a
non-superuser database owner with no CREATEDB or CREATEROLE privilege. The
backend receives only this account's password; `DB_ADMIN_PASSWORD` stays in the
database container. The schema owner can apply Django migrations. Back up data
and keys separately; never use `down -v` as an upgrade procedure.

Initialization scripts run only on empty volumes. Existing PostgreSQL volumes
need an explicit administrator-reviewed role/ownership/password migration;
changing environment variables does not rewrite existing roles or passwords.
The verification workflow creates its own new volumes and does not convert or
modify the local SQLite database. The previously running local app still uses
SQLite until its settings and any desired data migration are addressed separately.

## Repeatable PostgreSQL verification

With Docker Desktop/Engine running and Python 3 available:

```bash
python scripts/verify_postgresql.py
```

Requires Docker Compose 2.24.4+ (`!override`). The script creates a gitignored
`.env.postgres.local` with random secrets, uses project `itsm-pgverify`, and builds
the same production backend and database images. PostgreSQL and Redis remain
internal; only the verification backend publishes `127.0.0.1:18000`.
It migrates `sigai_verify`, checks migration drift and deployment settings,
pre-creates `test_sigai_verify` using the cluster administrator, and runs tests
as the **unprivileged** application account with `--keepdb`. Tests use the real
PostgreSQL and Redis services, not SQLite or an in-memory cache.

The custom test runner makes existing test clients use HTTPS and clears only
this isolated Redis between cases. It retains production settings, password
hashers, TLS, middleware, permissions, and throttles. Existing account-lockout
tests still patch the IP throttle as originally written to isolate lockout
behavior. A separate acceptance test verifies the HTTP redirect and readiness
exception. Never point this runner at a shared/production Redis instance.

After success, the script collects static files, starts Gunicorn, and checks
`http://127.0.0.1:18000/healthz/`. `/healthz/` checks database/cache connectivity
and is the sole HTTPS-redirect exemption; business endpoints still redirect HTTP.
Use the following to stop only this verification stack while retaining its data:

```bash
docker compose -p itsm-pgverify --env-file .env.postgres.local -f docker-compose.yml -f docker-compose.postgres-test.yml stop
```

The scope is migrations, authentication/MFA/JWT, asset CRUD, assignment lifecycle,
encrypted fields, and the existing security tests. It is not a full frontend,
load, concurrency, backup/restore, or email/notification test.


## Transactional email and scheduled notifications

See [EMAIL_VERIFICATION.md](EMAIL_VERIFICATION.md) for implementation, tests and
operational limits. Production now requires the public frontend `SITE_URL`
(HTTPS origin) plus SMTP `EMAIL_HOST` and `DEFAULT_FROM_EMAIL`. Configure
`EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` or
`EMAIL_USE_SSL`, and `EMAIL_TIMEOUT` in `.env.production.local`; no credentials
are checked into source. The PostgreSQL test override deliberately uses the
in-memory email backend and must not be deployed as the mail configuration.

After migrating and validating SMTP configuration, start the optional worker:

```bash
docker compose --env-file .env.production.local --profile notifications up -d notification_worker
```

Password recovery and scheduled notifications require this worker (or the
`process_notifications` management command scheduled externally). Watch EmailLog
failed/sending outcomes. An SMTP acceptance result is not proof of inbox delivery.
The PostgreSQL verifier now also runs automated notification/password-reset tests.
