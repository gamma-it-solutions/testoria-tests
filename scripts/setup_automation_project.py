"""
One-time setup script: creates the 'Testoria Automation' project with nested
test suites in Testoria and persists all IDs to StaticData_{ENV}.json.

Run once per environment before executing the test suite:
    python -m scripts.setup_automation_project
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from api_core.api_facade import ApiFacade
from api_core.Objects.General.user import AuthUser
from api_core.Objects.General.project import Project, TestSuite
from data.StaticData import StaticData


def main() -> None:
    site = os.getenv("ACTUAL_SITE", "FEATURE").upper()
    api_link = os.getenv(f"{site}_API_LINK")
    admin_username = os.getenv(f"{site}_ADMIN_USERNAME")
    admin_password = os.getenv(f"{site}_ADMIN_PASSWORD")

    print(f"[setup] Connecting to {api_link} as {admin_username}")
    client = ApiFacade(base_url=api_link)
    admin = AuthUser(username=admin_username, password=admin_password)
    assert client.login(admin), "Login failed"

    # --- project ---
    project = client.projects.create_project(
        Project(
            name="Testoria Automation",
            description=(
                "Permanent project for automated regression tests. "
                "Test cases in this project are linked to pytest node IDs "
                "and results are posted automatically after each CI run."
            ),
        )
    )
    assert project and project.id, "Failed to create automation project"
    print(f"[setup] Created project '{project.name}' id={project.id}")

    # --- root suite ---
    root_suite = client.projects.create_suite(
        project.id,
        TestSuite(name="Automation Tests", description="Root suite for all automated test cases"),
    )
    assert root_suite and root_suite.id, "Failed to create root suite"
    print(f"[setup] Created root suite '{root_suite.name}' id={root_suite.id}")

    # --- sub-suites ---
    sub_suite_defs = [
        ("auth",       "Authentication",      "Login, logout, and session management tests"),
        ("projects",   "Project Management",  "Project CRUD, suite management, and archival tests"),
        ("test_cases", "Test Cases",          "Test case creation, updates, filtering, and deletion tests"),
        ("test_runs",  "Test Runs",           "Run lifecycle, result submission, and progress tracking tests"),
        ("reports",    "Reports",             "Dashboard, analytics, run reports, and custom report tests"),
        ("users",      "Users",               "User management UI and API tests"),
    ]

    suite_ids: dict = {}
    for key, name, description in sub_suite_defs:
        suite = client.projects.create_suite(
            project.id,
            TestSuite(name=name, description=description, parent_suite_id=root_suite.id),
        )
        assert suite and suite.id, f"Failed to create sub-suite '{name}'"
        suite_ids[key] = suite.id
        print(f"[setup]   Sub-suite '{name}' id={suite.id}")

    # --- standing project for tests that need an existing target (project_default) ---
    default_project = client.projects.create_project(
        Project(
            name="Default Test Project",
            description="Standing project/suite target for tests that need pre-existing data.",
        )
    )
    assert default_project and default_project.id, "Failed to create default project"
    default_suite = client.projects.create_suite(
        default_project.id,
        TestSuite(name="Default Suite", description="Standing suite target"),
    )
    assert default_suite and default_suite.id, "Failed to create default suite"
    print(f"[setup] Created default project '{default_project.name}' id={default_project.id} "
          f"suite_id={default_suite.id}")

    # --- persist ---
    static_data = StaticData(site)
    static_data.update("project_automation", {
        "id": project.id,
        "name": project.name,
        "root_suite_id": root_suite.id,
        "suites": suite_ids,
    })
    static_data.update("project_default", {
        "id": default_project.id,
        "name": default_project.name,
        "suite_id": default_suite.id,
    })

    print(f"\n[setup] StaticData_{site}.json updated successfully.")
    print(f"[setup] Next step: run  python -m scripts.seed_test_cases")


if __name__ == "__main__":
    main()
