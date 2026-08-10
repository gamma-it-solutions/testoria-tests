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
  # pytest writes the XML even when tests fail, but only at sessionfinish — so a
  # missing file means the session never got there: a collection error, an OOM
  # kill, a timeout. Nothing to recover in that case; the live reporter's
  # per-test posts are what survive it.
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

# Not failing the build must not mean failing quietly. A misconfigured key (a
# 403 from the wrong project scope) is permanent, not transient: it produced a
# green run #56 that published nothing, which is the exact silent-drop this
# script exists to prevent. Surface it where someone will see it — a GitHub
# annotation and the job summary — while still exiting 0.
report_failure() {
  detail="$1"
  echo "[testoria-upload] WARNING upload failed — results were NOT published." >&2
  echo "[testoria-upload]   $detail" >&2
  if [ -n "${GITHUB_ACTIONS:-}" ]; then
    echo "::error title=Testoria results not published::$detail"
    if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
      {
        echo "### ⚠️ Testoria results were NOT published"
        echo ""
        echo "The suite ran, but the upload failed. This does not fail the build —"
        echo "check it before trusting the run in Testoria."
        echo ""
        echo '```'
        echo "$detail"
        echo '```'
      } >> "$GITHUB_STEP_SUMMARY"
    fi
  fi
}

run_upload() {
  # Capture so the failure detail (e.g. "This API key is scoped to project N")
  # reaches the annotation instead of being lost in step logs.
  if out="$(testoria upload "$@" 2>&1)"; then
    echo "$out"
    return 0
  fi
  echo "$out" >&2
  report_failure "$(echo "$out" | grep -i 'error' | tail -1 | cut -c1-300)"
  return 1
}

if [ -n "$RUN_ID" ]; then
  echo "[testoria-upload] uploading $XML into existing run $RUN_ID"
  run_upload "$XML" --run "$RUN_ID" || true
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
  report_failure "No run id and no project_automation.id in StaticData_${ACTUAL_SITE:-FEATURE}.json. Rebuild: python -m scripts.setup_automation_project && python -m scripts.seed_test_cases"
  exit 0
fi

echo "[testoria-upload] live reporter opened no run — creating one in project $PROJECT_ID"
run_upload "$XML" \
  --project "$PROJECT_ID" \
  --create-run "${RUN_NAME:-Automation upload}" \
  --close-on-finish || true

exit 0
