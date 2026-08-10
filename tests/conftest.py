import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Iterator, Optional, Tuple

import pytest
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

from api_core.api_facade import ApiFacade
from api_core.Objects.Builder.test_run_builder import TestRunBuilder
from api_core.Objects.General.test_run import TestResult
from api_core.Objects.General.user import AuthUser
from data.StaticData import StaticData
from ui_core.Pages.BasePage import BasePage
from utils.path_utils import get_project_directory

load_dotenv()

_run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

# Shared state for the Testoria live reporter.
# Populated by the testoria_run session fixture; consumed by pytest_runtest_logreport.
_reporter: dict = {}


def pytest_addoption(parser):
    parser.addoption("--no-headless", action="store_true", default=False,
                     help="Run browser in visible (non-headless) mode")


class Users:
    def __init__(self, site: str) -> None:
        self.admin_user = AuthUser(
            username=os.getenv(f"{site}_ADMIN_USERNAME"),
            password=os.getenv(f"{site}_ADMIN_PASSWORD"),
        )
        self.default_password = os.getenv("DEFAULT_PASSWORD")


@pytest.fixture(scope="session")
def project_root() -> Path:
    return get_project_directory()


@pytest.fixture(scope="session", autouse=True)
def setup(project_root: Path) -> Iterator[Tuple[Users, str, ApiFacade, Any]]:
    site = os.getenv("ACTUAL_SITE", "FEATURE").upper()
    link = os.getenv(f"{site}_LINK")
    api_link = os.getenv(f"{site}_API_LINK")

    users = Users(site)
    ff_client = ApiFacade(base_url=api_link)
    assert ff_client.login(users.admin_user), f"Login failed for {users.admin_user.username}"

    static_data = StaticData(site)

    yield users, link, ff_client, static_data

    ff_client.api_client.close()


@pytest.fixture(scope="function")
def browser(request: Any) -> Iterator[Any]:
    headless = not request.config.getoption("--no-headless")
    # Extra Chromium flags, space-separated. Empty locally; k8s/job-ui.yaml sets
    # container-specific ones (see BROWSER_ARGS in k8s/config.env).
    browser_args = os.getenv("BROWSER_ARGS", "").split()
    with sync_playwright() as p:
        br = p.chromium.launch(headless=headless, args=browser_args)
        try:
            yield br
        finally:
            _save_final_screenshot(br, request)
            try:
                page_obj = BasePage(br)
                page_obj.get_current_page().close()
            except Exception:
                pass
            br.close()


def _save_final_screenshot(browser: Any, request: Any) -> None:
    """Always capture the browser state at the end of the test and upload to Testoria."""
    try:
        folder = get_project_directory("reports") / "screenshots" / _run_id
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{request.node.name}.png"
        page = browser.contexts[0].pages[0]
        page.screenshot(path=str(path), full_page=True)

        # call phase has already fired, so result_id is available now
        ff_client = _reporter.get("ff_client")
        result_id = _reporter.get("result_ids", {}).get(request.node.nodeid)
        if ff_client and result_id:
            ff_client.test_runs.upload_attachment(result_id, str(path))
    except Exception:
        pass


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture(scope="function")
def logger(request: Any) -> Iterator[Tuple[logging.Logger, Callable]]:
    test_name = request.node.name
    site = os.getenv("ACTUAL_SITE", "FEATURE").upper()
    log_folder = get_project_directory("reports") / "logs" / _run_id
    log_folder.mkdir(parents=True, exist_ok=True)

    log = logging.getLogger(test_name)
    log.setLevel(logging.INFO)
    handler = logging.FileHandler(log_folder / f"{test_name}_{site}.log")
    handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
    log.addHandler(handler)

    def log_info(lg: logging.Logger, message: str) -> None:
        lg.info(message)

    yield log, log_info
    handler.close()
    log.removeHandler(handler)


# ---------------------------------------------------------------------------
# Testoria live reporter
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def testoria_run(setup: Any) -> Iterator[Optional[int]]:
    """
    Creates a Testoria test run at the start of the session, attaches all
    known automation test cases, and closes the run when the session ends.
    Results are submitted in real time by pytest_runtest_logreport below.
    """
    users, link, ff_client, static_data = setup

    automation = static_data.get("project_automation")
    project_id: Optional[int] = automation.get("id") if automation else None
    case_map: dict = static_data.automation_test_cases

    if not project_id or not case_map:
        # Loud, not silent: a stale StaticData_{SITE}.json (e.g. after the target
        # database is reset) otherwise drops every result while the suite stays
        # green and CI looks perfectly healthy. See tech-debt TD-011.
        print(
            "\n[testoria-reporter] DISABLED — no Testoria run will be created and "
            "no results will be uploaded.\n"
            f"[testoria-reporter]   project_automation.id={project_id!r}, "
            f"mapped cases={len(case_map)}\n"
            "[testoria-reporter]   Fix: python -m scripts.setup_automation_project "
            "&& python -m scripts.seed_test_cases\n",
            flush=True,
        )
        yield None
        return

    site = os.getenv("ACTUAL_SITE", "FEATURE").upper()
    # RUN_LABEL ties the Testoria run back to whatever produced it — a CI build, a
    # k8s Job, a laptop. Optional: unset locally, the name is unchanged.
    label = os.getenv("RUN_LABEL", "").strip()
    run_name = f"Automation Run {datetime.now().strftime('%Y-%m-%d %H:%M')} [{site}]"
    if label:
        run_name = f"{run_name} {label}"

    run = (
        TestRunBuilder()
        .with_name(run_name)
        .with_environment(site)
        .build()
    )
    created = ff_client.test_runs.create_run(project_id, run)
    if not created:
        yield None
        return

    ff_client.test_runs.set_run_cases(created.id, list(case_map.values()))

    _reporter["ff_client"] = ff_client
    _reporter["run_id"] = created.id
    _reporter["case_map"] = case_map

    # Publish the run id so any surface can link to it: CI reads this file to build
    # the step summary, and the printed line makes it greppable in raw job logs.
    run_url = f"{link.rstrip('/')}/test-runs/{created.id}"
    print(f"\n[testoria-reporter] run {created.id} — {run_url}\n", flush=True)
    try:
        id_file = get_project_directory("reports") / "testoria_run_id.txt"
        id_file.parent.mkdir(parents=True, exist_ok=True)
        id_file.write_text(f"{created.id}\n{run_url}\n")
    except Exception:
        pass

    yield created.id

    ff_client.test_runs.close_run(created.id)
    _reporter.clear()


def _capture_log(report: Any) -> str:
    """Extract the 'Captured log call' section from a report."""
    for title, content in getattr(report, "sections", []):
        if "log call" in title.lower():
            return content.strip()
    return ""


def _build_comment(report: Any) -> str:
    """Build a comment combining log output and (for failures) the traceback."""
    log = _capture_log(report)
    if report.failed and report.longrepr:
        tb = str(report.longrepr).strip()
        parts = [p for p in (log, "--- Error ---", tb) if p]
        return "\n".join(parts)[:1500]
    return log[:1000]


def pytest_runtest_logreport(report: Any) -> None:
    """Submit a test result to the active Testoria run after each test call."""
    if report.when != "call":
        return

    ff_client = _reporter.get("ff_client")
    run_id = _reporter.get("run_id")
    case_map = _reporter.get("case_map", {})

    if not ff_client or not run_id:
        return

    tc_id: Optional[int] = case_map.get(report.nodeid)
    if not tc_id:
        return

    if report.passed:
        status = "passed"
    elif report.failed:
        status = "failed"
    else:
        # Result statuses are passed|failed|blocked|no_run; 'skipped' is a compat shim
        # the API normalises away and is being removed.
        status = "no_run"

    comment = _build_comment(report)

    result = TestResult(test_case_id=tc_id, status=status, comment=comment)
    try:
        submitted = ff_client.test_runs.submit_result(run_id, result)
        if submitted and submitted.id:
            _reporter.setdefault("result_ids", {})[report.nodeid] = submitted.id
    except Exception:
        pass
