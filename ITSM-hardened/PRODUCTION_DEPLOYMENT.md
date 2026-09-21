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

See `backend/.env.example` and `frontend/.env.example` for the full,
current list with generation instructions. At minimum, production requires:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django signing key |
| `JWT_SIGNING_KEY` | JWT signing key — **must differ from `SECRET_KEY`** |
| `FERNET_KEY` | Encrypts license keys and MFA/TOTP secrets at rest |
| `DB_PASSWORD` | PostgreSQL password |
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
cp backend/.env.example backend/.env      # fill in real values
cp frontend/.env.example frontend/.env    # set VITE_API_URL
docker compose --env-file backend/.env build
docker compose --env-file backend/.env up -d
docker compose --env-file backend/.env run --rm backend python manage.py migrate
docker compose --env-file backend/.env run --rm backend python manage.py createsuperuser
docker compose --env-file backend/.env run --rm backend python manage.py collectstatic --noinput
```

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
