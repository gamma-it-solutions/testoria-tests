"""
Render a test-run summary into the GitHub Actions job summary.

    python scripts/ci_summary.py reports/junit/api.xml "API regression"

Reads the JUnit XML pytest wrote and the Testoria run id the reporter recorded in
reports/testoria_run_id.txt, and appends a table plus a direct link to the run to
$GITHUB_STEP_SUMMARY. Falls back to stdout when that variable is absent, so the
same command is useful locally.

Deliberately stdlib-only and run with `if: always()`: it must not add a
supply-chain dependency, and it must still report when the tests failed.
"""

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def read_junit(path: Path) -> dict:
    root = ET.parse(path).getroot()
    # pytest emits <testsuites><testsuite .../></testsuites>; older versions emit
    # a bare <testsuite>. Accept either.
    suite = root.find("testsuite") if root.tag == "testsuites" else root
    if suite is None:
        raise ValueError(f"no <testsuite> element in {path}")

    total = int(suite.get("tests", 0))
    errors = int(suite.get("errors", 0))
    failures = int(suite.get("failures", 0))
    skipped = int(suite.get("skipped", 0))
    return {
        "total": total,
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
        "passed": total - failures - errors - skipped,
        "time": float(suite.get("time", 0.0)),
        "failed_names": [
            f"{case.get('classname', '')}::{case.get('name', '')}"
            for case in suite.iter("testcase")
            if case.find("failure") is not None or case.find("error") is not None
        ],
    }


def testoria_link() -> str:
    """The reporter writes '<id>\\n<url>' here; absent means it never ran."""
    id_file = REPO_ROOT / "reports" / "testoria_run_id.txt"
    if not id_file.exists():
        return ""
    lines = id_file.read_text().strip().splitlines()
    if len(lines) < 2:
        return ""
    return f"[Testoria run #{lines[0]}]({lines[1]})"


def main() -> int:
    xml_path = REPO_ROOT / sys.argv[1] if len(sys.argv) > 1 else None
    title = sys.argv[2] if len(sys.argv) > 2 else "Test run"

    lines = [f"## {title}", ""]

    if not xml_path or not xml_path.exists():
        lines += [
            f"No JUnit XML at `{sys.argv[1] if len(sys.argv) > 1 else '?'}` — "
            "pytest did not get far enough to write one. Check the step log.",
            "",
        ]
    else:
        try:
            r = read_junit(xml_path)
        except Exception as exc:  # a malformed report must not fail the build
            lines += [f"Could not parse `{xml_path.name}`: {exc}", ""]
        else:
            verdict = "✅ all passed" if not (r["failures"] or r["errors"]) else "❌ failures"
            lines += [
                f"**{verdict}** — {r['passed']}/{r['total']} passed in {r['time']:.1f}s",
                "",
                "| Passed | Failed | Errors | Skipped | Total |",
                "|---:|---:|---:|---:|---:|",
                f"| {r['passed']} | {r['failures']} | {r['errors']} | {r['skipped']} | {r['total']} |",
                "",
            ]
            if r["failed_names"]:
                lines += ["<details><summary>Failed tests</summary>", ""]
                lines += [f"- `{name}`" for name in r["failed_names"]]
                lines += ["", "</details>", ""]

    link = testoria_link()
    if link:
        lines += [f"Results uploaded live to {link}.", ""]
    else:
        lines += [
            "> ⚠️ No Testoria run was recorded for this build — results were **not** "
            "uploaded. Usually a stale `data/StaticData_{SITE}.json` after an "
            "environment reset; see `docs/06-generated/reporter-map.md`.",
            "",
        ]

    body = "\n".join(lines)
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(body + "\n")
    print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
