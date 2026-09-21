# Security Overview

This document describes the security controls actually implemented in this
codebase as of this hardening pass. It intentionally does not describe
aspirational controls, infrastructure that must be configured by whoever
operates this application (see `PRODUCTION_DEPLOYMENT.md`), or anything not
verified in code during this review.

This document, and the hardening work behind it, is **not** a substitute
for an independent penetration test. See `SECURITY_CHECKLIST.md` for what
still needs manual/external validation before a real production launch.

## Authentication

- **JWT** via `djangorestframework-simplejwt`. Access tokens are
  short-lived; refresh tokens rotate on every use and the previously-used
  refresh token is blacklisted (`ROTATE_REFRESH_TOKENS` /
  `BLACKLIST_AFTER_ROTATION` in `config/settings/base.py`), so a replayed
  stolen refresh token is rejected. Regression test:
  `backend/config/test_security_headers.py::JwtRotationSecurityTests`.
- **JWT signing key** (`JWT_SIGNING_KEY`) is a separate secret from
  Django's `SECRET_KEY`; `production.py` refuses to start if they're equal
  or if either is missing.
- **MFA/TOTP** (`authentication/models.py`): `pyotp`-based TOTP. The
  `mfa_secret` field is encrypted at rest with the same Fernet-backed
  `EncryptedCharField` used for license keys (previously plaintext — see
  `SECURITY_HARDENING.md`).
- **Account lockout**: the login endpoint
  (`authentication.serializers.CustomTokenObtainPairSerializer`) locks an
  **email address** for 15 minutes after 5 failed attempts, using the
  shared cache (Redis in production, so this is consistent across every
  gunicorn worker). Locked-out and merely-wrong-password responses are
  identical in shape/status, so the endpoint does not reveal account
  existence. This is separate from, and in addition to, the per-request
  `LoginRateThrottle` (5/min). Regression tests:
  `backend/authentication/test_security.py::LoginLockoutSecurityTests`.
- **Password policy**: enforced via Django's configured validators
  (`AUTH_PASSWORD_VALIDATORS` in `base.py`) plus the app's own complexity
  rule in the registration/reset serializers.

## Authorization

- Role-based access control (`RoleBasedPermission`) plus per-direction
  object scoping (`scope_attachments` and equivalent queryset filtering)
  on every viewset that touches organizational data — a user cannot see
  or act on assets/attachments/audit logs belonging to another direction
  regardless of guessed IDs. Regression tests in `assets/test_security.py`
  and `audit/test_security.py` cover cross-direction access, IDOR-style ID
  guessing, and public-registration privilege escalation.
- Every protected endpoint requires authentication server-side; frontend
  role checks are UX only and are never trusted for authorization.

## File Security

- Upload validation (`assets/serializers.py`): extension allow-list, MIME
  type, magic-byte/signature check, and Office/zip-structure validation
  reject executable and disguised files (e.g. HTML/SVG mislabeled as an
  image).
- **Downloads are authenticated and authorized**, not served as static
  files. `assets/views.py PieceJointeViewSet.download` reuses the same
  queryset scoping and RBAC as every other endpoint, so a user cannot
  fetch an attachment outside their direction even with a valid file ID.
  `MEDIA_ROOT` must never be exposed directly by a reverse proxy — doing
  so would bypass this authorization entirely (see
  `PRODUCTION_DEPLOYMENT.md`). The frontend fetches attachments through
  the authenticated API client (JWT Bearer header), not a plain link,
  since a browser navigation would not carry the Authorization header.
  Regression test:
  `assets/test_security.py::test_attachment_download_is_scoped_to_authenticated_users_direction`.

## Rate Limiting / Abuse Protection

- `config/ddos_middleware.py`: per-IP request-count and block tracking.
- `LoginRateThrottle` (DRF): 5/min on the login endpoint.
- Both, plus the account-lockout cache keys above, use Django's `cache`
  framework, backed by **Redis in production**
  (`config/settings/production.py`) specifically so these counters are
  shared across every worker process — a `LocMemCache` (the dev default)
  would let an attacker bypass all of this simply by landing on a
  different worker.
- Client IP resolution (`config/utils.py get_client_ip`) only trusts
  `X-Forwarded-For` up to `TRUSTED_PROXY_COUNT` hops (default `0` — never
  trust it). An unconfigured or misconfigured deployment fails safe to
  "trust nothing," not "trust everything." The same logic gates
  `SECURE_PROXY_SSL_HEADER` for `X-Forwarded-Proto`.

## Cryptography

- **Fernet** (`assets/models.py encrypt_value/decrypt_value` and
  `EncryptedCharField`) protects license keys and MFA/TOTP secrets at
  rest. The key (`FERNET_KEY`) is required and validated at startup in
  production; there is a low-entropy fallback key-derivation path from
  `SECRET_KEY` for local development only, which `production.py` makes
  unreachable by requiring `FERNET_KEY` explicitly.
- **JWT** signed with `HS256` using the dedicated `JWT_SIGNING_KEY`.
- Passwords are hashed with Django's configured password hashers
  (PBKDF2 by default); this codebase does not implement custom password
  hashing.

## Security Headers

`config/middleware.py SecurityHeadersMiddleware` sets
`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`,
`Content-Security-Policy`, `Permissions-Policy`, and
`Referrer-Policy` on every response. `production.py` additionally sets
`SECURE_SSL_REDIRECT`, HSTS (1 year, includeSubDomains, preload),
and secure/HttpOnly/SameSite cookie flags. The frontend's own
`nginx.conf` sets an equivalent, further-tightened CSP (no
`unsafe-inline`/`unsafe-eval`) for the static build, since a plain nginx
static-file server does not otherwise send any of these headers — only
Vite's *dev* server did, which is one reason `npm run dev` must never be
used in production (see `PRODUCTION_DEPLOYMENT.md`).

## Logging / Audit

- `audit/signals.py` logs create/update/delete on tracked models. Password
  and license-key fields are explicitly redacted (`'********'`) before
  being written to the audit log or application log.
- Client IP recorded in audit logs uses the same safe `get_client_ip`
  resolution as rate limiting (see above) — not raw, spoofable
  `X-Forwarded-For`.

## Known Limitations / Out of Scope for This Pass

- **This is application-level hardening, not a penetration test.**
  Nothing here substitutes for independent security testing before a
  real production launch.
- Several DDD-style subpackages (`identity/`, `events/`, `inventory/`,
  parts of `assets/`, `licenses/`, `organizations/`, `procurement/`)
  exist in the codebase but are **not wired into URL routing** and are
  not part of the live request path — they were not hardened or relied
  upon for any control described above, and some contain pre-existing,
  unrelated bugs (see `SECURITY_HARDENING.md`).
- MFA backup/recovery codes (`mfa_backup_codes` field) are defined but not
  currently issued anywhere in the live flow; if this is wired up in the
  future, codes must be hashed (like passwords), not stored in plaintext
  or merely encrypted, since they are single-use secrets.
- Trivy/Semgrep dependency and container scanning is wired into CI
  (`.github/workflows/ci.yml`) but was not runnable in the environment
  this hardening pass was performed in (no Docker daemon, no network
  access to fetch the scanners) — treat the first CI run on this branch
  as the first real execution of those scans.
