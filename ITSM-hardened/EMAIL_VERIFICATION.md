# Email and notification implementation / verification

This builds on the existing Notification, NotificationPreference and EmailLog
models and the production PostgreSQL Docker stack. It does not add new triggers
for asset assignment, asset retirement, maintenance, or system updates.

## Local Development

Local development uses Django's console backend:
`EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`. No SMTP server
or SMTP credentials are required. Copy `backend/.env.example` to `backend/.env`
and configure the other local prerequisites, including a generated Fernet key.
Development settings explicitly select the console backend.

Set `SITE_URL=http://localhost:5173`, matching the frontend port published by
`docker-compose.dev.yml`. If you run the frontend on another origin, set
`SITE_URL` to that origin in `backend/.env` for both the web server and worker.

Password-reset and notification emails are queued. The notification worker must
be running to process them; the development Compose file does not start it
automatically. After applying migrations and starting the development backend,
run this command from the project directory in a separate terminal:

```bash
docker compose -f docker-compose.dev.yml exec backend python manage.py process_notifications --loop
```

For a backend running directly on the host, run
`python manage.py process_notifications --loop --settings=config.settings.development`
from `backend`, using the same environment and database as the web server.
Emails, including password-reset links, are printed in the worker terminal.
Copy the reset link from there into your browser. Console output is local
inspection only: real SMTP delivery is **not tested** by this setup.

Production uses the real SMTP backend with environment variables and real
credentials supplied by the deployment team, as documented below.

## Implemented behavior

### Production configuration

Docker passes SMTP host, port, username, password, TLS/SSL choice, timeout,
sender, SITE_NAME and SITE_URL from environment variables. No credentials are
embedded in source. Production defaults to Django's SMTP backend. Startup
rejects absent SMTP host/sender, plaintext SMTP, conflicting TLS/SSL switches,
invalid timeouts and a SITE_URL that is not an HTTPS frontend origin.
Use `.env.production.example` copied to `.env.production.local`, then replace
all placeholders. SITE_URL must be the actual frontend origin (for example
`https://assets.your-domain.example`), without a path or trailing slash.

No production SMTP credentials were provided. The verification Docker override
explicitly uses Django's in-memory test email backend and a `.test` sender.
It must not be used as a production mail configuration.

### Password recovery

- POST `/api/v1/auth/password-reset/` accepts an email and always returns the
  same acknowledgement for known, unknown, disabled and passwordless accounts.
  The request queues an encrypted email address without looking up accounts or
  performing SMTP work. This avoids the account-dependent SMTP timing leak.
- Requests are limited to five per hour per IP and one queued request per
  normalized email per 60 seconds (Redis atomic cooldown). Confirmation is
  limited to twenty attempts per hour per IP. Public endpoints ignore stale JWTs.
- The worker creates a random 256-bit token; only its SHA-256 digest is stored.
  Tokens expire after one hour by default, are invalidated by reissue/password
  changes, and are consumed atomically under PostgreSQL row locks. Old queued
  requests (over ten minutes) are discarded instead of mailing a stale request.
- Email contains text and HTML alternatives, a trusted SITE_URL link, and the
  expiry duration. The token is in the URL fragment, not the URL query/path.
  The public reset page removes the fragment from browser history, submits the
  token in a POST body, validates confirmation, handles errors and returns the
  user to login. It does not automatically authenticate the user.
- Existing password validators apply. Successful reset invalidates every active
  reset token and blacklists outstanding refresh tokens. JWT password-state
  checking invalidates existing access tokens as well. Enabling this claim also
  means JWTs created before this deployment require users to log in again.
- Recovery is a user-requested security email, so optional alert/email opt-outs
  do not suppress it. Failed delivery invalidates its token. Tokens and SMTP
  exception text are never stored in EmailLog or application logs.

### Expiration notifications

The existing contract and warranty checks now use valid model fields and Django
text/HTML templates. UUID metadata is converted to strings for JSON storage.
Contract alerts go to active global administrators, matching the existing
contract-alert API. Warranty alerts follow global-role/direction asset access.
Non-admin authenticated users cannot invoke the organization-wide alert checks.
Threshold input is restricted to 1-365 days and admin triggers are rate-limited.

Each recipient/resource/type/expiration date has a database-unique event key.
Repeated/overlapping runs and different thresholds cannot duplicate that event;
a changed expiration date is a new event. A one-to-one EmailLog prevents duplicate
mail queue entries. Delivery uses an atomic pending-to-sending claim, so overlapping
workers cannot submit the same queued email twice.

Per-type preferences suppress scheduled notifications. Global email opt-outs
retain the in-app notification and record the email as skipped. Existing user
email_notifications/warranty_alerts preferences are also honored. Preferences,
active status and access scope are checked again when a queued email is sent.
The existing daily/weekly digest flags remain stored but digest aggregation is
not implemented by this change; they do not replace individual alert opt-ins.

EmailLog records pending, sending, sent, failed or skipped outcomes. `sent` means
the configured backend accepted the message; it does not prove inbox delivery.
Failures record only the exception class to avoid retaining credentials/tokens.
Zero accepted messages and template errors are failures too.

## Running the worker

Apply migrations first. Run one batch (suitable for a host scheduler every minute):

```bash
docker compose --env-file .env.production.local run --rm backend python manage.py process_notifications
```

Or start the optional long-running production service:

```bash
docker compose --env-file .env.production.local --profile notifications up -d notification_worker
```

The worker drains reset/email queues every 30 seconds and checks expiration events
every hour. It inherits the backend's non-root image, restricted capabilities,
networks, database TLS and environment. It publishes no host ports. Interval,
alert interval, threshold and batch size can be configured through command options.
Running the worker is required: web requests enqueue work and never perform SMTP.

## SMTP verification when credentials become available

Connection/authentication check (does not send a message):

```bash
docker compose --env-file .env.production.local run --rm backend python manage.py check_smtp
```

An operator can explicitly request a multipart smoke email with
`check_smtp --to <approved-recipient>`. The command refuses to call a test backend
an SMTP test. Successful SMTP acceptance still requires checking the recipient's
inbox/provider records to verify delivery. No such SMTP connection or message was
attempted during this task.

## Automated verification

The repeatable command is:

```bash
python scripts/verify_postgresql.py
```

It builds the production backend, applies the two new migrations to PostgreSQL,
checks migration drift/deployment settings, runs the prior security/API regression
suite plus notification/reset tests, and checks live Gunicorn readiness. The
isolated project is `itsm-pgverify`; the tests use PostgreSQL 15.19 with verified
TLS and real Redis. No existing SQLite data is moved or altered.

Email tests explicitly use `django.core.mail.backends.locmem.EmailBackend`.
They verify recipient, sender, subject, plain-text and HTML content, trusted links,
preferences, delivery failures, authorization, event deduplication, worker claims,
token expiry/reissue/reuse, password validation, throttles and JWT revocation.
Concurrency tests use real PostgreSQL transactions and independent thread
connections. Configuration tests only import production settings: they do not
connect to the SMTP host named in those test fixtures.

Frontend tests use Vitest, React Testing Library and jsdom. They cover valid and
missing tokens, history scrubbing, mismatched passwords, expired links, rate
limits and generic request acknowledgement. HTTP responses are mocked in these
component tests; this is not a real-browser/live-SMTP end-to-end test.

Final verification on 2026-09-28:

- `python scripts/verify_postgresql.py`: exit 0; **79 tests passed in 60.336s**
  against PostgreSQL 15.19 with TLSv1.3 and the restricted application role.
  Test labels: `authentication.tests`, `authentication.test_security`,
  `assets.tests`, `assets.test_security`, `audit.tests`, `audit.test_security`,
  `config.test_security_headers`, `assets.test_postgresql`,
  `notifications.tests`, `authentication.test_password_reset`.
  This includes the six configuration tests, queued role/direction changes,
  concurrent deduplication/worker claims, reset expiry/single use/hash storage,
  account-neutral responses, login-token revocation, preferences, multipart
  bodies and simulated SMTP failures. Migration application/checks, migration
  drift detection, `check --deploy`, static collection and live Gunicorn
  readiness also passed. Output is saved locally in `email-verification.log`.
- `npm test` from `frontend`: **6 tests passed**, one test file, 27.71s.
  The initial sandboxed attempt failed before running tests with `spawn EPERM`;
  the authorized rerun outside the sandbox passed without source changes.
- From the project directory:
  `docker compose -p itsm-pgverify --env-file .env.postgres.local -f docker-compose.yml -f docker-compose.postgres-test.yml build frontend`:
  exit 0. The Node 22 production stage ran `tsc -b && vite build` successfully.
  Existing large-chunk and ineffective dynamic-import warnings remain.

Email delivery assertions used Django's in-memory test backend; SMTP failures
were simulated. No production SMTP connection, authentication or delivery was
tested. Frontend HTTP responses were mocked.

The working tree was clean at the start of this final verification; the existing
implementation was already present in commit `1cf0674`. No application code was
changed and no commit was created during this verification. Only this report was
updated to finish the interrupted task.

## Operational limits

- Production SMTP, verified sender/domain, SPF/DKIM/DMARC and inbox delivery remain
  untested/unconfigured; the operator must supply real configuration and test it.
- SMTP and database commits cannot guarantee exactly-once external delivery.
  Failed/sending rows are not automatically retried because the server may have
  accepted the message before an ambiguous timeout or worker crash. Operators
  must inspect provider logs before explicitly requeuing an alert. A recovery
  user can request a fresh link after cooldown. Monitor failed/sending EmailLog
  rows and processing reset jobs; the worker must be running for timely email.
- The default notification window is one alert per resource/expiry/recipient,
  not daily reminders or escalation milestones. Old historical notifications
  without dedupe keys are not retroactively reconstructed into event keys.
- Digest aggregation, bounce webhooks and delivery receipts are not implemented.
  No new asset/maintenance/system-update event trigger was invented.
- Reset tokens in the fragment are removed after the page loads; reloading that
  stripped URL requires reopening the email link. Treat the reset email as a secret.

## Files changed for this task

Configuration/deployment:
- `.env.production.example`, `backend/.env.example`
- `backend/config/settings/base.py`, `backend/config/settings/production.py`
- `backend/config/urls.py`
- `docker-compose.yml`, `docker-compose.postgres-test.yml`
- `scripts/verify_postgresql.py`
- `frontend/Dockerfile`, `frontend/.dockerignore` (Node 22 for the existing Vite engine requirement; exclude host dependencies)

Password recovery:
- `backend/authentication/models.py`, `backend/authentication/views.py`
- `backend/authentication/password_reset.py`, `backend/authentication/test_password_reset.py`
- `backend/authentication/migrations/0006_passwordresetrequest_passwordresettoken.py`

Notifications:
- `backend/notifications/models.py`, `services.py`, `views.py`, `tests.py`, `delivery.py`
- `backend/notifications/management/__init__.py`, `management/commands/__init__.py`
- `backend/notifications/management/commands/process_notifications.py`, `check_smtp.py`
- `backend/notifications/migrations/0002_emaillog_notification_notification_dedupe_key_and_more.py`
- `backend/notifications/templates/notifications/email/contract_alert.html` and `.txt`
- `backend/notifications/templates/notifications/email/warranty_expiration.html` and `.txt`
- `backend/notifications/templates/notifications/email/password_reset.html` and `.txt`

Frontend:
- `frontend/package.json`, `frontend/package-lock.json`
- `frontend/src/App.tsx`, `frontend/src/api/passwordReset.ts`
- `frontend/src/pages/ForgotPasswordPage.tsx`, `ResetPasswordPage.tsx`, `ResetPasswordPage.test.tsx`

Documentation: `EMAIL_VERIFICATION.md`, `PRODUCTION_DEPLOYMENT.md`.
Earlier PostgreSQL hardening files remain in the working tree; they are not new
email-task changes. See the prior PostgreSQL report for that baseline.
