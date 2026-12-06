# syntax=docker/dockerfile:1.7
# Stage 1: Isolated dependency build in virtual environment (prod deps only)
FROM python:3.12-slim-bookworm AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Minimal, OS-patched, non-root runtime image
FROM python:3.12-slim-bookworm AS runtime

ARG APP_VERSION=1.0.0
LABEL org.opencontainers.image.title="api-python" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.description="Hardened multi-stage FastAPI service" \
      org.opencontainers.image.source="https://github.com/rahulgoyaldevops/docker" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION="${APP_VERSION}" \
    PATH="/opt/venv/bin:$PATH"

# Patch OS packages to remediate base-image CVEs and create fixed non-root UID
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid 10001 --create-home --shell /sbin/nologin appuser

WORKDIR /app
COPY --from=builder --chown=10001:10001 /opt/venv /opt/venv
COPY --chown=10001:10001 app ./app

USER 10001:10001
EXPOSE 8080

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2)"]

# Exec JSON form ensures uvicorn runs as PID 1 and handles SIGTERM gracefully
ENTRYPOINT ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--no-access-log"]
