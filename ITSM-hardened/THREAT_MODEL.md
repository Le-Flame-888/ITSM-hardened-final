# Threat Model

Lightweight, code-grounded threat model for this ITSM application —
scoped to what was actually reviewed during this hardening pass, not a
formal STRIDE/DREAD exercise. See `SECURITY.md` for the controls referenced
below and `SECURITY_CHECKLIST.md` for what still needs independent
validation.

## System summary

Django REST API (JWT auth) + React SPA, PostgreSQL, Redis (cache/rate
limiting). Manages IT assets, licences, attachments, and an audit trail
for an organization with multiple "directions" (departments) that must
not see each other's data.

## Trust boundaries

1. **Browser ↔ reverse proxy** — untrusted. Anything here can be attacker
   controlled: headers, payloads, timing.
2. **Reverse proxy ↔ backend/frontend containers** — trusted *only* if
   `TRUSTED_PROXY_COUNT` is configured correctly and the proxy actually
   overwrites (not appends to) `X-Forwarded-For`/`X-Forwarded-Proto`. If
   that assumption is wrong, this boundary collapses into boundary 1 —
   see `SEC-003`/`SEC-009` in `SECURITY_HARDENING.md`.
3. **Backend ↔ Postgres/Redis** — trusted, internal-only Docker network,
   not exposed to boundary 1 at all.
4. **One authenticated user's "direction" ↔ another's** — the main
   internal trust boundary this app enforces. A user in one direction must
   never read/write another direction's assets, attachments, or (for
   non-privileged roles) audit data.
5. **Frontend JS ↔ backend API** — the frontend is fully untrusted from
   the backend's perspective; every authorization decision described in
   `SECURITY.md` is re-enforced server-side regardless of what the SPA
   shows or hides in its UI.

## Actors

- **Anonymous/unauthenticated attacker** — internet-reachable via
  boundary 1. Can attempt login brute force, credential stuffing, probe
  for IDOR via guessed IDs, attempt file-upload abuse.
- **Authenticated low-privilege user (employee)** — can attempt horizontal
  privilege escalation (another direction's data) or vertical escalation
  (admin-only endpoints, role/permission tampering via mass assignment).
- **Authenticated admin/super-admin** — high blast radius by design (can
  see audit logs, manage users/roles); compromise of this account is the
  most damaging single-account compromise in the system.
- **Malicious/compromised dependency or CI runner** — supply-chain risk;
  partially mitigated by `pip-audit`/`npm audit`/Bandit in CI, not by a
  lockfile-hash-pinning or SBOM process (not implemented here).
- **Operator error** — e.g. running `seed_data` against production,
  misconfiguring `TRUSTED_PROXY_COUNT`, exposing `MEDIA_ROOT` directly via
  the reverse proxy. Treated as a real threat actor in this model because
  the consequences (data wipe, spoofable rate limiting, IDOR) are
  identical to a malicious actor achieving the same state.

## Key attack scenarios considered, and current mitigation

| Scenario | Mitigation | Residual risk |
|---|---|---|
| Credential stuffing / brute force against login | Account lockout (email-keyed, Redis-shared) + IP throttle | Distributed credential stuffing across many accounts, each below the per-account threshold, is not specifically rate-limited beyond the per-IP throttle |
| Stolen/leaked refresh token replayed later | Rotation + blacklist-on-reuse | A refresh token stolen and used *before* the legitimate user's next refresh is still valid until then — no device/session binding is implemented |
| IDOR on assets/attachments via guessed UUIDs | Per-direction queryset scoping + RBAC on every endpoint, including the attachment `download` action | Relies on every current and future endpoint consistently applying the same scoping — no automatic enforcement mechanism (e.g. row-level security at the DB layer) backs this up |
| Malicious file upload (webshell, disguised executable) | Extension + MIME + magic-byte + Office-structure validation | No malware/antivirus scanning (e.g. ClamAV) is integrated — a well-formed-but-malicious file of an allowed type (e.g. a PDF with an embedded exploit) would not be caught |
| Attacker forges `X-Forwarded-For`/`-Proto` to bypass rate limiting or HTTPS enforcement | `TRUSTED_PROXY_COUNT`, default-deny | Entirely dependent on correct operator configuration — see boundary 2 above |
| Database dump/leak | Passwords hashed (PBKDF2); MFA secrets and license keys Fernet-encrypted | `FERNET_KEY` itself is a single, non-rotated key stored as an env var — compromise of the host/container environment compromises it too (no HSM/KMS integration) |
| XSS via stored content or a compromised dependency | CSP (no `unsafe-inline`/`unsafe-eval` in the production nginx config), React's default output escaping | CSP is same-origin `script-src 'self'`; a genuine same-origin script injection (e.g. via an admin-uploaded, served-as-`text/html` file) is not modeled here — attachments are never served inline as HTML from the app's own origin, by design of the `download` endpoint's `Content-Disposition: attachment` |
| Operator runs `seed_data` against production | Refuses unless `DEBUG=False` **and** `--force` | Still possible with explicit `--force`; this is a deliberate escape hatch, not a hard block |
| Reverse-proxy misconfiguration exposes `/media/` directly | Documented requirement in `PRODUCTION_DEPLOYMENT.md`; app itself never serves `/media/` | Not enforced by code — a misconfigured reverse proxy can still reintroduce this; consider a startup check or a media-serving smoke test in CI/deploy |
| Container escape / host compromise | Non-root containers, `cap_drop: ALL`, `no-new-privileges`, no `docker.sock` mount, internal-only DB/cache network | Standard Docker isolation, not gVisor/Kata-level sandboxing; a kernel-level container-escape exploit is out of scope for application-level hardening |

## Explicitly out of scope for this threat model

- Physical/host security of wherever these containers actually run.
- Social engineering / phishing against end users or administrators.
- Denial of service at the network layer (volumetric attacks) — the
  application-level DDoS middleware is a basic per-IP request counter, not
  a substitute for a real DDoS-mitigation service in front of the reverse
  proxy.
- Anything in the dormant, unwired DDD subpackages (`identity/`, `events/`,
  `inventory/`, etc.) — they are not part of the live attack surface.
