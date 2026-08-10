# The tag MUST match `playwright==1.51.0` in requirements.txt.
# Bump both together, otherwise Playwright refuses to drive the bundled browsers.
# This image already carries Chromium/Firefox/WebKit and their OS dependencies,
# so no `playwright install` is needed at build time.
FROM mcr.microsoft.com/playwright/python:v1.51.0-noble

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Dependencies first — this layer stays cached until requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt

COPY . .

# conftest.py writes reports/{junit,logs,screenshots}/ relative to the project root.
RUN mkdir -p reports/junit reports/logs reports/screenshots

# ENTRYPOINT/CMD split: `args:` alone replaces CMD, so a manifest can supply just
# pytest flags. The k8s Jobs override `command:` as well, because they chain
# scripts/upload_results.sh after pytest while preserving its exit code — see
# k8s/job-*.yaml. Default to the API layer: `-m api` is authoritative because
# pytest.ini runs with --strict-markers and every test class carries a layer
# marker.
ENTRYPOINT ["pytest"]
CMD ["-m", "api", "-v"]
