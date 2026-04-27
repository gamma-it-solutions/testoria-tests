import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Iterator, Tuple

import pytest
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

from api_core.api_facade import ApiFacade
from api_core.Objects.General.user import AuthUser
from data.StaticData import StaticData
from ui_core.Pages.BasePage import BasePage
from utils.path_utils import get_project_directory

load_dotenv()

_run_id = datetime.now().strftime("%Y%m%d_%H%M%S")


def pytest_addoption(parser):
    parser.addoption("--no-headless", action="store_true", default=False,
                     help="Run browser in visible (non-headless) mode")


class Users:
    def __init__(self, site: str) -> None:
        self.admin_user = AuthUser(
            username=os.getenv(f"{site}_ADMIN_USERNAME", "admin"),
            password=os.getenv(f"{site}_ADMIN_PASSWORD", "Admin123"),
        )
        self.default_password = os.getenv("DEFAULT_PASSWORD", "Testing_123!")


@pytest.fixture(scope="session")
def project_root() -> Path:
    return get_project_directory()


@pytest.fixture(scope="session", autouse=True)
def setup(project_root: Path) -> Iterator[Tuple[Users, str, ApiFacade, Any]]:
    site = os.getenv("ACTUAL_SITE", "FEATURE").upper()
    link = os.getenv(f"{site}_LINK", "https://testoria.gammait.net")
    api_link = os.getenv(f"{site}_API_LINK", "https://api.testoria.gammait.net")

    users = Users(site)
    ff_client = ApiFacade(base_url=api_link)
    assert ff_client.login(users.admin_user), f"Login failed for {users.admin_user.username}"

    static_data = StaticData(site)

    yield users, link, ff_client, static_data

    ff_client.api_client.close()


@pytest.fixture(scope="function")
def browser(request: Any) -> Iterator[Any]:
    headless = not request.config.getoption("--no-headless")
    with sync_playwright() as p:
        br = p.chromium.launch(headless=headless)
        try:
            yield br
        finally:
            _save_failure_screenshot(br, request)
            try:
                page_obj = BasePage(br)
                page_obj.get_current_page().close()
            except Exception:
                pass
            br.close()


def _save_failure_screenshot(browser: Any, request: Any) -> None:
    if request.node.rep_call.failed if hasattr(request.node, "rep_call") else False:
        try:
            folder = get_project_directory("reports") / "screenshots" / _run_id
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / f"{request.node.name}.png"
            page = browser.contexts[0].pages[0]
            page.screenshot(path=str(path), full_page=True)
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
