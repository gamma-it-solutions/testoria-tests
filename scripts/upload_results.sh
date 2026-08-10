#!/usr/bin/env sh
#
# Publish a JUnit XML report to Testoria with the `testoria` CLI.
#
#     scripts/upload_results.sh reports/junit/api.xml "CI #12 api (main)"
#
# Used by .github/workflows/tests.yml and by the k8s Jobs so the two cannot
# drift. Deliberately POSIX sh — it runs inside the Playwright image too.
#
# **This script never fails its caller.** It always exits 0. Publishing results
# is a backstop for the in-process live reporter (docs/06-generated/reporter-map.md);
# a reporting problem must not turn a green suite red, nor a red suite into an
# infrastructure error. Everything that goes wrong is logged instead.
set -u

XML="${1:-}"
RUN_NAME="${2:-}"

if [ -z "$XML" ]; then
  echo "[testoria-upload] usage: upload_results.sh <junit.xml> [run-name]" >&2
  exit 0
fi

# TESTORIA_URL falls back to the environment under test, which is what the
# suite already targets.
TESTORIA_URL="${TESTORIA_URL:-${FEATURE_API_LINK:-}}"
export TESTORIA_URL

if [ -z "${TESTORIA_API_KEY:-}" ]; then
  echo "[testoria-upload] TESTORIA_API_KEY not set — skipping upload."
  echo "[testoria-upload]   Mint one: Profile -> API keys, or \`testoria key create\`."
  exit 0
fi
if [ -z "$TESTORIA_URL" ]; then
  echo "[testoria-upload] no TESTORIA_URL or FEATURE_API_LINK — skipping upload." >&2
  exit 0
fi
if [ ! -f "$XML" ]; then
  # pytest writes the XML even when tests fail, so a missing file means the
  # session died before reporting — a collection error, an OOM kill, a timeout.
  echo "[testoria-upload] no JUnit XML at $XML — nothing to upload." >&2
  exit 0
fi

if ! command -v testoria >/dev/null 2>&1; then
  echo "[testoria-upload] testoria CLI not installed — skipping upload." >&2
  echo "[testoria-upload]   It ships in requirements.txt; run pip install -r requirements.txt." >&2
  exit 0
fi

# Prefer the run the live reporter already opened: uploading into it keeps one
# run per session instead of creating a second. Safe to overlap — results upsert
# on (run, case) and an unchanged resubmit writes no history row.
RUN_ID=""
if [ -f reports/testoria_run_id.txt ]; then
  RUN_ID="$(head -1 reports/testoria_run_id.txt 2>/dev/null || true)"
fi

if [ -n "$RUN_ID" ]; then
  echo "[testoria-upload] uploading $XML into existing run $RUN_ID"
  testoria upload "$XML" --run "$RUN_ID" || \
    echo "[testoria-upload] WARNING upload failed — results were not published." >&2
  exit 0
fi

# No run: the reporter was disabled (usually a stale StaticData after an
# environment reset — see tech-debt TD-011). Create one so the results survive.
PROJECT_ID="$(
  python3 -c "import json,os;print(json.load(open('data/StaticData_%s.json' % os.environ.get('ACTUAL_SITE','FEATURE').upper()))['project_automation']['id'])" 2>/dev/null \
  || python -c "import json,os;print(json.load(open('data/StaticData_%s.json' % os.environ.get('ACTUAL_SITE','FEATURE').upper()))['project_automation']['id'])" 2>/dev/null \
  || true
)"

if [ -z "$PROJECT_ID" ]; then
  echo "[testoria-upload] WARNING no run id and no project_automation.id in StaticData —" >&2
  echo "[testoria-upload]   results were NOT published. Rebuild with:" >&2
  echo "[testoria-upload]   python -m scripts.setup_automation_project && python -m scripts.seed_test_cases" >&2
  exit 0
fi

echo "[testoria-upload] live reporter opened no run — creating one in project $PROJECT_ID"
testoria upload "$XML" \
  --project "$PROJECT_ID" \
  --create-run "${RUN_NAME:-Automation upload}" \
  --close-on-finish || \
  echo "[testoria-upload] WARNING upload failed — results were not published." >&2

exit 0
