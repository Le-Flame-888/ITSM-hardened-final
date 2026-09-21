# Security Checklist

Practical pre-launch checklist. Items are grouped by who's responsible.
Checked items were verified during this hardening pass (see
`SECURITY_HARDENING.md` for detail and `SECURITY.md` for what each control
actually does); unchecked items are explicitly **not** done and need
action before a real production launch.

**This checklist, and the hardening pass behind it, is not a penetration
test.** Passing every item here reduces known risk; it does not prove the
absence of vulnerabilities. Budget for an independent security review
before handling real/sensitive organizational data.

## Application — verified this pass

- [x] `DEBUG=False` enforced structurally (`production.py` requires it via
      the settings module choice; `SECRET_KEY`/`FERNET_KEY`/`JWT_SIGNING_KEY`
      checks fail startup if misconfigured)
- [x] No hardcoded secrets in source (final sweep — see below)
- [x] `SECRET_KEY`, `JWT_SIGNING_KEY`, `FERNET_KEY` distinct, required,
      validated at startup
- [x] Account lockout + rate limiting, Redis-backed (correct across
      multiple workers)
- [x] JWT refresh rotation + blacklist-on-reuse
- [x] MFA/TOTP secrets encrypted at rest
- [x] File upload validation (extension/MIME/magic-byte/structure)
- [x] File downloads authenticated and authorized (no direct `/media/`
      exposure)
- [x] Per-direction authorization enforced server-side on every reviewed
      endpoint
- [x] Security headers present (CSP, X-Frame-Options, HSTS, etc.)
- [x] `X-Forwarded-For`/`-Proto` not trusted by default
- [x] Sensitive fields (passwords, keys) redacted from logs/audit trail
- [x] `pip-audit`: 0 known vulnerabilities (after upgrades)
- [x] `npm audit`: 0 known vulnerabilities (after removing unused `xlsx`
      + `npm audit fix`)
- [x] Bandit SAST: 10 findings reviewed, 9 false positives, 1 real
      (`seed_data` guard) fixed
- [x] Backend test suite passes (20/20 live-path tests; dormant/unwired
      DDD subpackages and root-level ad hoc scripts excluded and
      documented)
- [x] Frontend production build succeeds cleanly
- [x] `manage.py check` and `manage.py check --deploy` clean under
      production settings (with real-shaped test env values)

## Application — NOT done, needs action

- [ ] Independent penetration test / external security review
- [ ] Malware/antivirus scanning on uploaded files (e.g. ClamAV
      integration) — current validation is type/structure only, not
      content-safety scanning
- [ ] MFA backup/recovery codes are defined in the model but unused in the
      live flow; if implemented, must be hashed, not stored plaintext or
      merely encrypted (see `SECURITY_HARDENING.md`)
- [ ] Automated re-encryption pass for any `mfa_secret` values that
      predate the SEC-006 fix (they remain plaintext until the row is
      next saved otherwise)
- [ ] SBOM generation / dependency lockfile hash-pinning
      (`requirements-hashes.txt` exists but still has placeholder values —
      not usable with `--require-hashes` yet, inherited from before this
      pass)
- [ ] Formal data-retention policy for audit logs
- [ ] Rate limiting beyond per-IP/per-account (e.g. distributed
      credential-stuffing detection across many low-and-slow accounts)
- [ ] Fix the two pre-existing, unrelated bugs in dormant DDD subpackages
      if they're ever wired up (`Enum` misuse in
      `inventory/domain/entities/inventory_sync.py` and similar in
      `assets/domain`) — currently dead code, not urgent
- [ ] Pre-existing frontend lint errors (React hooks best-practice
      warnings in `ReformePage.tsx`/`StockSituationPage.tsx`, one unused
      variable) — code quality, not security, left as non-blocking in CI

## Infrastructure — operator responsibility, NOT provided by this repo

- [ ] TLS/HTTPS termination + certificate renewal (reverse proxy)
- [ ] Firewall rules restricting inbound traffic to the reverse proxy only
- [ ] Confirm the reverse proxy actually overwrites (never appends to)
      `X-Forwarded-For`/`X-Forwarded-Proto` before setting
      `TRUSTED_PROXY_COUNT > 0` — verify manually, don't assume
- [ ] Confirm `MEDIA_ROOT` is never served directly by the reverse proxy
      (only through the authenticated Django download endpoint)
- [ ] Backups: PostgreSQL (dump/WAL) and the `backend_media` volume
- [ ] Log shipping/aggregation and alerting (auth failures, lockouts,
      DDoS-middleware blocks, 5xx rates)
- [ ] Secret management beyond `.env` files for multi-host/team
      deployments (Vault, cloud KMS, Docker/K8s secrets)
- [ ] Scheduled dependency/image updates and re-scans (CI runs
      `pip-audit`/`npm audit`/Trivy per-commit, but base OS images need
      periodic rebuilds even with no code changes)
- [ ] `docker compose config` / actual `docker build` validation — **not
      run during this pass** (no Docker daemon available in the
      environment this work was done in); only YAML syntax was validated
      with a Python parser. Run a real build before trusting these files.
- [ ] Trivy/Semgrep container and code scanning — wired into
      `.github/workflows/ci.yml` but not executed during this pass for
      the same reason (no Docker daemon / no network access to the
      scanners here); the first CI run on this branch is effectively the
      first real execution
- [ ] Incident response runbook beyond the basics in
      `PRODUCTION_DEPLOYMENT.md`
- [ ] Compliance/regulatory requirements specific to your organization

## Final source sweep (see SECURITY_HARDENING.md / final review)

- [x] No hardcoded passwords/API keys/JWT secrets/Fernet keys/DB
      credentials found outside test fixtures
- [x] No `DEBUG = True` in `production.py`
- [x] No `runserver`/`npm run dev` in the production Dockerfile paths
      (only in the explicitly-separate `dev` build stages)
- [x] PostgreSQL and Redis publish no host ports in `docker-compose.yml`
- [x] No `docker.sock` mounted anywhere
- [x] No `privileged: true` containers
