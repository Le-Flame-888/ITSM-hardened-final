"""Build and verify the production backend on an isolated PostgreSQL stack.

Run from any directory with Python 3 and Docker Compose >= 2.24.4.
Existing application databases are not imported, reset, or deleted.
"""
import argparse
import base64
import os
from pathlib import Path
import secrets
import subprocess


ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / '.env.postgres.local'
COMPOSE = ['docker', 'compose', '-p', 'itsm-pgverify', '--env-file', str(ENV),
           '-f', str(ROOT / 'docker-compose.yml'),
           '-f', str(ROOT / 'docker-compose.postgres-test.yml')]
TESTS = ['authentication.tests', 'authentication.test_security', 'assets.tests',
         'assets.test_security', 'audit.tests', 'audit.test_security',
         'config.test_security_headers', 'assets.test_postgresql',
         'notifications.tests', 'authentication.test_password_reset']


def run(*args):
    subprocess.run([*COMPOSE, *args], cwd=ROOT, check=True)


def backend(*args):
    run('run', '--rm', '--no-deps', 'backend', 'python', 'manage.py', *args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-build', action='store_true')
    args = parser.parse_args()
    if not ENV.exists():
        values = {
            'SECRET_KEY': secrets.token_urlsafe(64),
            'JWT_SIGNING_KEY': secrets.token_urlsafe(64),
            'FERNET_KEY': base64.urlsafe_b64encode(secrets.token_bytes(32)).decode(),
            'DB_PASSWORD': secrets.token_hex(24), 'DB_ADMIN_PASSWORD': secrets.token_hex(24),
            'REDIS_PASSWORD': secrets.token_hex(24),
            'DB_NAME': 'sigai_verify', 'DB_USER': 'sigai_verify',
            'ALLOWED_HOSTS': 'localhost,127.0.0.1,testserver',
            'CORS_ALLOWED_ORIGINS': 'https://localhost',
            'CSRF_TRUSTED_ORIGINS': 'https://localhost',
            'VITE_API_URL': 'https://localhost/api/v1/', 'SITE_URL': 'https://localhost',
        }
        ENV.write_text(''.join(f'{key}={value}\n' for key, value in values.items()), encoding='utf-8')
    # Refuse operator-shell overrides or editing that could target another DB.
    values = dict(line.split('=', 1) for line in ENV.read_text().splitlines()
                  if line and not line.startswith('#'))
    for key in ('DB_NAME', 'DB_USER'):
        if os.environ.get(key, values.get(key)) != 'sigai_verify':
            raise SystemExit(f'{key} must be sigai_verify for this isolated verifier.')
    run('config', '--quiet')
    if not args.no_build:
        run('build', 'postgres', 'backend')
    run('up', '-d', '--wait', 'postgres', 'redis')
    backend('migrate', '--noinput')
    backend('migrate', '--check')
    backend('makemigrations', '--check', '--dry-run')
    backend('check', '--deploy')
    result = subprocess.run([*COMPOSE, 'exec', '-T', 'postgres', 'psql', '-U', 'postgres',
                             '-tAc', "SELECT 1 FROM pg_database WHERE datname = 'test_sigai_verify'"],
                            cwd=ROOT, check=True, capture_output=True, text=True)
    if result.stdout.strip() != '1':
        run('exec', '-T', 'postgres', 'createdb', '-U', 'postgres', '-O', 'sigai_verify',
            'test_sigai_verify')
    backend('shell', '-c',
            'from django.db import connection; '
            'c=connection.cursor(); c.execute("SELECT version(), current_user"); print(c.fetchone()); '
            'c.execute("SELECT ssl, version FROM pg_stat_ssl WHERE pid=pg_backend_pid()"); print(c.fetchone())')
    backend('test', *TESTS, '--testrunner=config.postgres_runner.PostgreSQLRunner',
            '--keepdb', '--noinput', '--verbosity', '2')
    backend('collectstatic', '--noinput')
    run('up', '-d', '--no-deps', '--wait', 'backend')
    run('exec', '-T', 'backend', 'python', '-c',
        'import urllib.request; '
        'r=urllib.request.urlopen("http://127.0.0.1:8000/healthz/"); '
        'assert r.status == 200; print("Gunicorn readiness:", r.read().decode())')
    print('PostgreSQL verification passed. Isolated backend readiness: http://127.0.0.1:18000/healthz/')


if __name__ == '__main__':
    main()
