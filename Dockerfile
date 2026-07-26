# syntax=docker/dockerfile:1.7
# SENTINEL Railway runtime image.
# The repository is copied as one build context instead of naming every source
# directory in a separate COPY instruction.  This prevents Railway/BuildKit
# from failing early when a web upload omits a directory entry.  The signed
# runtime bundle remains a fallback and restores only files that are genuinely
# absent; it never overwrites source files already present in the repository.
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=180 \
    PORT=8080 \
    TZ=Asia/Tehran

WORKDIR /app

# Runtime-only operating-system packages.  Retry transient Debian mirror
# failures instead of turning a short network interruption into a failed deploy.
RUN set -eux; \
    attempts=0; \
    until [ "$attempts" -ge 3 ]; do \
      if apt-get update \
        && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
          adduser \
          ca-certificates \
          fonts-dejavu-core \
          gosu \
          tzdata; then \
        break; \
      fi; \
      attempts=$((attempts + 1)); \
      rm -rf /var/lib/apt/lists/*; \
      sleep $((attempts * 5)); \
    done; \
    test "$attempts" -lt 3; \
    rm -rf /var/lib/apt/lists/*; \
    addgroup --system sentinel; \
    adduser --system --ingroup sentinel --home /app --no-create-home sentinel

# Keep dependency installation in a cacheable layer.  Prefer binary wheels so
# Railway never has to compile cryptography/Pillow/psycopg from source.
COPY requirements.lock.txt /tmp/requirements.lock.txt
RUN python -m pip install \
      --no-cache-dir \
      --prefer-binary \
      --only-binary=:all: \
      --retries 8 \
      --timeout 180 \
      -r /tmp/requirements.lock.txt \
    && python -m pip check \
    && rm -f /tmp/requirements.lock.txt

# Copy the complete Railway build context in one operation.  .dockerignore
# removes only development/release artifacts; every runtime feature tree and
# all runtime source trees remain available; no nested fallback archive is required.
COPY . .

# Restore a missing source tree before compile/import checks. This makes the
# Railway build resilient when a web upload contains only the root bootstrap
# files plus the signed sentinel_runtime.zip fallback bundle.
RUN python restore_runtime.py --ensure \
    && python -m compileall -q \
      main.py bot.py config.py bot_runtime core modules services repositories handlers jobs ui scripts \
    && python main.py --check \
    && mkdir -p /app/data/backups /app/data/payment_receipts /app/logs \
    && chmod 0755 /app/scripts/docker-entrypoint.sh \
    && chown -R sentinel:sentinel /app

EXPOSE 8080

ENTRYPOINT ["/app/scripts/docker-entrypoint.sh"]

HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=5 \
  CMD ["python", "scripts/healthcheck.py", "--mode", "http", "--timeout", "5"]

CMD ["python", "main.py"]
