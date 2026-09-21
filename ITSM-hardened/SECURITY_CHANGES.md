# Security hardening

This copy contains focused security changes only.

## Fixed

- Public registration ignores `role` and `direction`; every public account is
  created as an unassigned `employee`.
- Password policy validation is enforced during account creation.
- Assets, assignments, licences, attachments, dashboard statistics, and exports
  are scoped by the authenticated user's direction.
- Cross-direction writes are rejected, not merely hidden from list responses.
- Audit-log list, detail, and export are restricted to super administrators and
  auditors.
- Attachments are limited to 10 MiB and an allow-list of PDF, PNG, JPEG, TXT,
  DOCX, and XLSX. Extension, MIME type, signature, and Office container
  structure are checked.
- Attachment records must belong to exactly one asset or maintenance ticket.
- CSP no longer permits inline or evaluated JavaScript.
- Production startup fails when `SECRET_KEY` or `FERNET_KEY` is absent.
- Docker Compose no longer uses default database/application secrets or expose
  PostgreSQL to the host.
- Vulnerable production dependencies were upgraded.

## Validation performed

- Seven focused Django security regression tests pass.
- Django system checks pass.
- `pip-audit`: no known vulnerabilities.
- `npm audit --omit=dev`: no known vulnerabilities.
- All modified Python files compile.

## Existing non-security issues left unchanged

- `licenses/domain/repositories/license_allocation_repository.py` contains an
  existing indentation error.
- The frontend TypeScript build reports unused imports in ArchivePage,
  ImprimantesPage, and ReformePage.
- `reportlab` is imported by the active asset export view but is absent from
  `backend/requirements.txt`; it was installed temporarily to run validation.
- `requirements-hashes.txt` still contains placeholder `GENERATE_HASH` values
  inherited from the original project and is not usable with
  `--require-hashes` until real hashes are generated.
