# Security Hardening — This Pass

This document is the changelog for the hardening pass performed in this
session, on top of the prior pass already recorded in `SECURITY_CHANGES.md`.
Findings are listed with severity, what was actually wrong, and what was
changed. Severity follows the usual CRITICAL/HIGH/MEDIUM/LOW/INFO scale and
is not inflated.

## CRITICAL

### SEC-001 — Attachment downloads bypassed all authorization
**File:** `backend/assets/serializers.py`, `backend/assets/views.py`
Attachments were exposed only via the raw `fichier` field, a direct
`/media/...` URL. Nothing in the codebase served `/media/` at all (neither
dev nor prod), so downloads were actually broken — but the natural "fix" an
operator would reach for (point nginx at `MEDIA_ROOT`) would have
reintroduced this as a real IDOR: anyone with a file's URL could download it
with zero authentication, bypassing the per-direction RBAC enforced
everywhere else.
**Fix:** Added an authenticated `download` action on `PieceJointeViewSet`
that reuses the viewset's existing scoped queryset and permission classes.
Made `fichier` write-only in the serializer; added `download_url`. Frontend
updated to fetch via the authenticated API client (blob download), since a
plain `<a href>` would not carry the JWT Authorization header.
**Test:** `assets/test_security.py::test_attachment_download_is_scoped_to_authenticated_users_direction`

### SEC-002 — Both Dockerfiles ran development servers
**File:** `backend/Dockerfile`, `frontend/Dockerfile`
Backend ran `manage.py runserver` (single-threaded, not meant for
production per Django's own docs). Frontend ran `npm run dev` (the Vite dev
server — no build optimization, no production CSP, not meant to be
internet-facing).
**Fix:** Multi-stage Dockerfiles. Backend now runs `gunicorn` as a non-root
user. Frontend is a static `vite build` served by `nginx-unprivileged`. A
separate `dev` stage exists in both, used only by `docker-compose.dev.yml`.

## HIGH

### SEC-003 — X-Forwarded-For trusted unconditionally (3 locations)
**File:** `config/ddos_middleware.py`, `audit/signals.py`,
`authentication/views.py`
All three read `HTTP_X_FORWARDED_FOR` directly with no trusted-proxy
validation, meaning any client could forge their apparent IP to reset
rate-limit counters, evade IP blocking, and forge their attributed IP in
audit logs.
**Fix:** Centralized `config/utils.py get_client_ip()`, gated by
`TRUSTED_PROXY_COUNT` (default `0` — never trust the header). Same pattern
applied to `SECURE_PROXY_SSL_HEADER` in `production.py`.

### SEC-004 — Rate limiting / lockout used a per-process cache
**File:** `config/settings/base.py` / `production.py`
`LocMemCache` is process-local. Behind multiple gunicorn workers, an
attacker could bypass IP blocking, the login throttle, and (once added,
see SEC-005) account lockout simply by distributing requests across
workers.
**Fix:** Production `CACHES` now points at Redis
(`django.core.cache.backends.redis.RedisCache`). `redis` added to
`docker-compose.yml`, not publicly exposed, password-protected.

### SEC-005 — Documented account lockout did not exist on the live path
**File:** `backend/authentication/serializers.py`
`SECURITY.md` (prior version) claimed a 5-attempt/15-minute lockout. The
only implementation of that logic lived in the `identity/` DDD app, which
is not wired into URL routing — the actual login endpoint had no lockout,
only a 5/min IP-based throttle (itself weakened by SEC-003).
**Fix:** Implemented real, email-keyed lockout in
`CustomTokenObtainPairSerializer.validate()`.
**Bug found while testing this fix:** the `except AuthenticationFailed`
block caught `rest_framework_simplejwt.exceptions.AuthenticationFailed`,
but `TokenObtainSerializer.validate()` actually raises
`rest_framework.exceptions.AuthenticationFailed` (simplejwt's is a
*subclass*, not the class raised) — so the except block never matched and
failures were silently never counted. Fixed by importing DRF's base
class.
**Tests:** `authentication/test_security.py::LoginLockoutSecurityTests`
(7 tests: below-threshold, exact threshold, correct password while locked,
wrong password while locked returns an identical response, lockout expiry,
a different source IP cannot bypass the lockout, successful login clears
the counter).

### SEC-006 — TOTP secret stored in plaintext
**File:** `backend/authentication/models.py`
`mfa_secret` was a plain `CharField`, while `assets/models.py` already had
a Fernet-backed `EncryptedCharField` in use for license keys. A database
leak would have permanently defeated MFA for every user with it enabled.
**Fix:** Changed the field type; migration
`authentication/migrations/0005_alter_customuser_mfa_secret.py` generated
and reviewed (a plain `ALTER COLUMN TYPE`, no data loss — existing
plaintext values remain readable and get transparently encrypted the next
time that user row is saved, per the field's `to_python` heuristic).
**Follow-up needed:** operators should force a re-save of existing rows
with `mfa_secret` set (e.g. a one-off management command) so previously
plaintext secrets actually become encrypted at rest, rather than waiting
for an incidental save.

## MEDIUM

### SEC-007 — Duplicate/wildcard CORS header on 429 responses
**File:** `config/ddos_middleware.py`
Hardcoded `Access-Control-Allow-Origin: *` on rate-limit responses,
separate from and inconsistent with the real `CORS_ALLOWED_ORIGINS`
allowlist enforced by `django-cors-headers`. Two `Access-Control-Allow-Origin`
headers on one response is invalid per the fetch spec and can cause
browsers to reject the response for legitimate origins.
**Fix:** Removed; `django-cors-headers` (earlier in `MIDDLEWARE`) already
adds the correct, origin-checked headers on the way out.

### SEC-008 — JWT signing key reused Django's SECRET_KEY
**File:** `config/settings/base.py` / `production.py`
**Fix:** Added `JWT_SIGNING_KEY`, required and validated distinct from
`SECRET_KEY` in production.

### SEC-009 — `SECURE_PROXY_SSL_HEADER` trusted unconditionally
**File:** `config/settings/production.py`
Same class of issue as SEC-003 but for `X-Forwarded-Proto`: without a
verified trusted proxy, a client reaching Django directly could set this
header themselves and be treated as already-HTTPS, skipping
`SECURE_SSL_REDIRECT` and secure-cookie behavior.
**Fix:** Gated behind `TRUSTED_PROXY_COUNT > 0`, same setting as SEC-003.

### SEC-010 — `CSRF_TRUSTED_ORIGINS` not set in production
**File:** `config/settings/production.py`
**Fix:** Added, required via env var. Affects cookie-authenticated
requests (e.g. Django admin) — no effect on the JWT API itself.

### SEC-011 — `seed_data` management command had no production guard
**File:** `backend/authentication/management/commands/seed_data.py`
Unconditionally deletes **all** users, directions, assets, attributions,
and licences, then recreates demo accounts — including a superuser —
using a password hardcoded in the file (`Password123!@#`). No
confirmation, no environment check. A single mistaken invocation against a
real database would be both destructive and plant a publicly-known
credential.
**Fix:** Refuses to run when `DEBUG=False` unless `--force` is passed;
dev behavior unchanged.

### SEC-012 — Unused, unfixable vulnerable frontend dependency
**File:** `frontend/package.json`
`xlsx@0.18.5` (SheetJS) has known prototype-pollution and ReDoS advisories
with **no available fix** on the npm registry version, and was not
imported anywhere in `frontend/src` — Excel export/import is handled
server-side (`openpyxl`). Pure attack surface for no functionality.
**Fix:** Removed. `npm audit fix` then resolved the remaining 7
advisories (react-router, nanoid, brace-expansion, browserslist, dompurify,
baseline-browser-mapping) with in-range, non-breaking upgrades — `npm
audit` now reports 0 vulnerabilities.

## LOW / INFORMATIONAL

- **Dependency CVEs (backend):** `Django` 5.2.16→5.2.17 (GEOS WKT
  DoS — GeoDjango isn't used here, low relevance but free to patch),
  `djangorestframework` 3.15.2→3.17.2 (a `DATA_UPLOAD_MAX_MEMORY_SIZE`
  bypass via `request.data`, and an `AdminRenderer` GET-data-disclosure
  issue — `AdminRenderer` isn't enabled in this app's
  `DEFAULT_RENDERER_CLASSES`, so not reachable, but patched anyway),
  `cryptography` 48.0.1→50.0.0 (X.509 chain-building DoS, wildcard-SAN
  over-permissiveness, and a PKCS#7/S-MIME Bleichenbacher-oracle issue —
  this app does neither certificate verification nor S/MIME decryption,
  but patched anyway since it's a zero-cost, in-range upgrade). Full test
  suite re-run after all three; no regressions.
- **Missing `reportlab` dependency:** `dashboard`/`assets` PDF export
  views import it at module load time but it was absent from
  `requirements.txt` (already flagged in `SECURITY_CHANGES.md` as
  installed "temporarily" during that pass's validation). Added properly
  this time.
- **`redis` / `gunicorn` / `whitenoise` added** to `requirements.txt` to
  support SEC-004 and SEC-002.
- **Frontend production build was actually broken**: `npm run build`
  failed on 8 pre-existing TypeScript strict-mode errors (unused imports
  in several pages, one mutation called with the wrong arity). Fixed
  narrowly, no behavior change, since a Docker image that can't be built
  makes SEC-002's fix moot. Verified with a clean `npm run build`.
- **`core/domain/exceptions.py`** used `Optional[dict]` without importing
  `Optional`, breaking test collection for several dormant DDD
  subpackages. Fixed (one-line import). These subpackages are still not
  wired into the live app; two other pre-existing bugs remain in them
  (an `Enum` misuse in `inventory/domain/entities/inventory_sync.py`, a
  similar issue in `assets/domain`) and were left alone as genuinely out
  of scope (dead code, non-security).
- **Bandit**: 10 findings, all LOW severity. 9 were false positives
  (password-redaction logic being flagged by a naive
  `hardcoded_password_string` heuristic, Django/DRF config key names, a
  validation-error string). The 10th was SEC-011 above.
- **Docker/Compose hardening** beyond SEC-002: `docker-compose.yml` now
  publishes no ports for Postgres/Redis at all (internal-only network),
  binds backend/frontend to `127.0.0.1` only, drops all Linux capabilities
  by default (`cap_drop: ALL`, minimal `cap_add` only where required for
  Postgres), sets `no-new-privileges`, removes source bind-mounts in favor
  of named volumes, and separates local development into
  `docker-compose.dev.yml`.

## What was intentionally NOT changed

- No working security mechanism was replaced without a documented reason
  above.
- Dormant DDD subpackages (`identity/`, `events/`, `inventory/`, parts of
  `assets/`, `licenses/`, `organizations/`, `procurement/`) were left
  unwired and unmodified beyond the one import-order bug fix — they are
  not part of the live application.
- `dashboard/views.py`'s bare `except: pass` around an Excel
  column-width calculation (Bandit B110) was left as-is: genuinely benign
  (worst case, a column isn't auto-sized), and not a security control.
