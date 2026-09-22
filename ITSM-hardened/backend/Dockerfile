# --- Build stage -------------------------------------------------------
FROM python:3.11-slim AS build

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# --- Dev stage (local development ONLY — never deploy this) --------------
# Used exclusively via docker-compose.dev.yml. Keeps the compiler toolchain
# and runs manage.py runserver with live source bind-mounted in, which is
# what makes local iteration convenient and is exactly why it must never be
# the image that reaches a production/staging environment.
FROM build AS dev

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=config.settings.development
COPY . .
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

# --- Runtime stage -------------------------------------------------------
FROM python:3.11-slim AS runtime

# Runtime-only system deps (psql client for entrypoint healthchecks /
# ops tooling; no compiler toolchain shipped in the final image).
RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-client \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1000 app \
    && useradd --uid 1000 --gid app --shell /usr/sbin/nologin --create-home app

WORKDIR /app

COPY --from=build /root/.local /home/app/.local
COPY --chown=app:app . .

RUN mkdir -p media staticfiles logs \
    && chown -R app:app /app

ENV PATH=/home/app/.local/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=config.settings.production

USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0) if urllib.request.urlopen('http://127.0.0.1:8000/healthz/').getcode()==200 else sys.exit(1)"

# Production WSGI server. Never run manage.py runserver in production:
# it is single-threaded, auto-reloads on file changes, and Django's own
# docs say it "has not gone through security audits or performance
# tests" for that use. Migrations are NOT run automatically here —
# run them as an explicit, reviewed deploy step
# (docker compose run --rm backend python manage.py migrate).
CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "30", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
