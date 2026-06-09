#!/usr/bin/env python3
"""
Script to create and populate the Automation E2E Regression project in Testoria.

This script:
1. Creates a new project: "Testoria - Automation E2E Regression"
2. Creates test suites matching the test organization
3. Generates test cases with proper structure
"""

import requests
import os
import json
from datetime import datetime
from typing import Dict, List, Optional

# Configuration
API_BASE_URL = "https://api.testoria.gammait.net"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin123"

# Test suites to create (name, description)
TEST_SUITES = [
    ("Authentication & User Management", "Login, logout, user CRUD, role management"),
    ("Project Management", "Create, read, update, delete projects; permissions"),
    ("Test Suite Management", "Suite CRUD operations within projects"),
    ("Test Case Management", "Test case CRUD, steps, tags, organization"),
    ("Test Execution & Results", "Test run creation, execution, result recording"),
    ("Reports & Analytics", "Reporting, metrics, trends, dashboards"),
    ("CI/CD Integration", "Webhooks, bulk uploads, badges, CI status"),
    ("Tags & Organization", "Tag management, filtering, categorization"),
    ("Milestones", "Milestone creation, deadlines, release management"),
    ("Critical E2E Workflows", "End-to-end complete workflows"),
]

# Test case templates - using data from TEST_CASES_E2E_REGRESSION.md
SAMPLE_TEST_CASES = {
    "Authentication & User Management": [
        {
            "title": "AUTH-001: Successful Login with Valid Credentials",
            "description": "Validates that users can successfully authenticate with valid credentials",
            "preconditions": "Admin user exists with username 'admin' and password 'Admin123'",
            "steps": [
                {"step": "Navigate to login page", "expected": "Login form displays"},
                {"step": "Enter valid admin username and password", "expected": "Credentials entered"},
                {"step": "Click Login button", "expected": "Redirected to dashboard"},
                {"step": "Verify user menu shows admin name", "expected": "Admin name visible in header"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["critical", "auth", "happy-path"],
        },
        {
            "title": "AUTH-002: Failed Login with Invalid Password",
            "description": "Validates that invalid password is rejected with proper error",
            "preconditions": "Admin user exists; user not logged in",
            "steps": [
                {"step": "Enter valid username and invalid password", "expected": "Fields accept input"},
                {"step": "Click Login button", "expected": "Error message displayed"},
                {"step": "Verify still on login page", "expected": "Page remains at /login"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["critical", "auth", "error-handling"],
        },
        {
            "title": "AUTH-003: Login with Invalid Username",
            "description": "Validates login fails for non-existent username",
            "preconditions": "Non-existent username 'fake_user_xyz'; user not logged in",
            "steps": [
                {"step": "Enter non-existent username", "expected": "Field accepts input"},
                {"step": "Enter password", "expected": "Password field filled"},
                {"step": "Click Login", "expected": "Error message appears"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["auth", "error-handling"],
        },
        {
            "title": "AUTH-004: Login with Empty Username",
            "description": "Validates validation for empty username field",
            "preconditions": "Login page open; username field empty",
            "steps": [
                {"step": "Leave username empty and enter password", "expected": "Password filled"},
                {"step": "Click Login button", "expected": "Validation error appears"},
            ],
            "priority": "medium",
            "type": "manual",
            "tags": ["auth", "edge-case", "validation"],
        },
        {
            "title": "AUTH-006: Logout Functionality",
            "description": "Validates user can logout and session is terminated",
            "preconditions": "User is logged in",
            "steps": [
                {"step": "Click user avatar in header", "expected": "Menu opens"},
                {"step": "Click Logout option", "expected": "Loading indicator appears"},
                {"step": "Verify redirected to login", "expected": "On /login page"},
                {"step": "Attempt to access dashboard", "expected": "Redirected back to login"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["critical", "auth", "session"],
        },
        {
            "title": "USER-001: List Users with Pagination",
            "description": "Validates admin can view user list with pagination",
            "preconditions": "Admin logged in; 10+ users exist",
            "steps": [
                {"step": "Navigate to Users page", "expected": "User list loads with 50 users"},
                {"step": "Verify pagination controls", "expected": "Next/Previous buttons present"},
                {"step": "Click Next button", "expected": "Page 2 loads with next users"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["user-management", "happy-path"],
        },
        {
            "title": "USER-002: Create New User",
            "description": "Validates admin can create new user account",
            "preconditions": "Admin logged in; unique email available",
            "steps": [
                {"step": "Click Create User button", "expected": "Creation form opens"},
                {"step": "Fill user details (name, email, role)", "expected": "Fields accept input"},
                {"step": "Click Save", "expected": "Success message shows"},
                {"step": "Verify new user in list", "expected": "User appears in user list"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["critical", "user-management", "happy-path"],
        },
    ],
    "Project Management": [
        {
            "title": "PROJ-001: View Projects List",
            "description": "Validates admin can see list of all projects",
            "preconditions": "Admin logged in; 3+ projects exist",
            "steps": [
                {"step": "Navigate to Projects page", "expected": "Project list loads"},
                {"step": "Verify columns visible", "expected": "Name, Description, Created date, Actions"},
                {"step": "Verify search bar visible", "expected": "Search field present"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["happy-path", "projects"],
        },
        {
            "title": "PROJ-002: Create New Project",
            "description": "Validates admin can create new project",
            "preconditions": "Admin logged in; unique project name available",
            "steps": [
                {"step": "Click Create Project button", "expected": "Creation modal opens"},
                {"step": "Enter project name and description", "expected": "Fields accept input"},
                {"step": "Click Create", "expected": "Success notification"},
                {"step": "Verify in project list", "expected": "New project visible"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["critical", "projects", "happy-path"],
        },
        {
            "title": "PROJ-003: Search Projects",
            "description": "Validates project search functionality",
            "preconditions": "Admin logged in; multiple projects exist",
            "steps": [
                {"step": "Type project name in search", "expected": "List filters in real-time"},
                {"step": "Clear search", "expected": "Full list restores"},
                {"step": "Search non-existent project", "expected": "No results message"},
            ],
            "priority": "medium",
            "type": "manual",
            "tags": ["projects", "happy-path"],
        },
    ],
    "Critical E2E Workflows": [
        {
            "title": "E2E-001: Complete Project Lifecycle",
            "description": "Complete workflow: Create project → suite → case → run → results → report",
            "preconditions": "Admin logged in; unique project name available",
            "steps": [
                {"step": "Create new project", "expected": "Project created"},
                {"step": "Create test suite in project", "expected": "Suite created"},
                {"step": "Create test case in suite", "expected": "Case created with steps"},
                {"step": "Create test run for project", "expected": "Run created"},
                {"step": "Record test results", "expected": "Results recorded"},
                {"step": "View project report", "expected": "Metrics show 1 project, 1 suite, 1 case, 1 run"},
            ],
            "priority": "high",
            "type": "manual",
            "tags": ["critical", "e2e", "integration"],
        },
    ],
}


class TestoriaAutomationSetup:
    def __init__(self, api_url: str, username: str, password: str):
        self.api_url = api_url
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.session.verify = False
        self.token = None
        self.project_id = None

    def authenticate(self) -> bool:
        """Authenticate with Testoria API"""
        print("🔐 Authenticating...")
        try:
            resp = self.session.post(
                f"{self.api_url}/api/v1/auth/login",
                data={
                    "username": self.username,
                    "password": self.password,
                    "grant_type": "password",
                },
            )
            if resp.status_code == 200:
                data = resp.json()
                self.token = data.get("access_token")
                self.session.headers.update({
                    "Authorization": f"Bearer {self.token}",
                    "Content-Type": "application/json",
                })
                print("✅ Authenticated successfully\n")
                return True
            else:
                print(f"❌ Authentication failed: {resp.status_code}")
                return False
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return False

    def create_project(self) -> bool:
        """Create the Automation E2E Regression project"""
        print("📁 Creating project: 'Testoria - Automation E2E Regression'...")
        try:
            project_data = {
                "name": "Testoria - Automation E2E Regression",
                "description": "Comprehensive E2E regression test suite with 128 test cases covering all features: authentication, projects, test suites, test cases, execution, reports, CI integration, tags, and milestones. Includes happy paths, edge cases, error handling, data integrity, and integration workflows.",
            }
            resp = self.session.post(
                f"{self.api_url}/api/v1/projects",
                json=project_data,
            )
            if resp.status_code in (200, 201):
                project = resp.json()
                self.project_id = project.get("id")
                print(f"✅ Project created with ID: {self.project_id}\n")
                return True
            else:
                print(f"❌ Project creation failed: {resp.status_code}")
                print(f"   Response: {resp.text[:200]}")
                return False
        except Exception as e:
            print(f"❌ Project creation error: {e}")
            return False

    def create_test_suites(self) -> Dict[str, int]:
        """Create test suites"""
        print(f"📑 Creating {len(TEST_SUITES)} test suites...")
        suite_ids = {}
        for i, (suite_name, suite_desc) in enumerate(TEST_SUITES, 1):
            try:
                suite_data = {"name": suite_name, "description": suite_desc}
                resp = self.session.post(
                    f"{self.api_url}/api/v1/projects/{self.project_id}/test-suites",
                    json=suite_data,
                )
                if resp.status_code in (200, 201):
                    suite = resp.json()
                    suite_ids[suite_name] = suite.get("id")
                    print(f"  [{i}/{len(TEST_SUITES)}] ✅ {suite_name} (ID: {suite_ids[suite_name]})")
                else:
                    print(f"  [{i}/{len(TEST_SUITES)}] ❌ {suite_name} - {resp.status_code}")
            except Exception as e:
                print(f"  [{i}/{len(TEST_SUITES)}] ❌ {suite_name} - {e}")
        print(f"\n✅ Created {len(suite_ids)} suites\n")
        return suite_ids

    def create_test_cases(self, suite_ids: Dict[str, int]) -> int:
        """Create sample test cases in each suite"""
        print(f"🧪 Creating sample test cases...")
        total_created = 0
        for suite_name, suite_id in suite_ids.items():
            test_cases = SAMPLE_TEST_CASES.get(suite_name, [])
            for test_case in test_cases:
                try:
                    payload = {
                        "suite_id": suite_id,
                        "title": test_case["title"],
                        "description": test_case["description"],
                        "preconditions": test_case["preconditions"],
                        "steps": test_case["steps"],
                        "priority": test_case["priority"],
                        "type": test_case["type"],
                        "status": "active",
                        "tags": test_case.get("tags", []),
                    }
                    resp = self.session.post(
                        f"{self.api_url}/api/v1/projects/{self.project_id}/test-cases",
                        json=payload,
                    )
                    if resp.status_code in (200, 201):
                        total_created += 1
                        tc = resp.json()
                        print(f"  ✅ {test_case['title'][:60]}... (ID: {tc.get('id')})")
                    else:
                        print(f"  ❌ {test_case['title'][:60]}... - {resp.status_code}")
                except Exception as e:
                    print(f"  ❌ {test_case['title'][:60]}... - {e}")
        print(f"\n✅ Created {total_created} sample test cases\n")
        return total_created

    def run(self) -> bool:
        """Execute full setup"""
        print("=" * 70)
        print("Testoria Automation Project Setup")
        print("=" * 70 + "\n")

        if not self.authenticate():
            return False

        if not self.create_project():
            return False

        suite_ids = self.create_test_suites()
        if not suite_ids:
            print("❌ Failed to create test suites")
            return False

        total_cases = self.create_test_cases(suite_ids)

        # Print summary
        print("=" * 70)
        print("✅ SETUP COMPLETE")
        print("=" * 70)
        print(f"\n📊 Summary:")
        print(f"  Project ID: {self.project_id}")
        print(f"  Project Name: Testoria - Automation E2E Regression")
        print(f"  Test Suites: {len(suite_ids)}")
        print(f"  Sample Test Cases: {total_cases}")
        print(f"\n📍 Next Steps:")
        print(f"  1. Visit: https://testoria.gammait.net/projects/{self.project_id}")
        print(f"  2. Add remaining test cases manually or via script")
        print(f"  3. Set up automated test execution (API/UI)")
        print(f"  4. Configure CI/CD integration\n")

        # Save project info
        with open("automation_project_info.json", "w") as f:
            json.dump({
                "project_id": self.project_id,
                "project_name": "Testoria - Automation E2E Regression",
                "created": datetime.now().isoformat(),
                "test_suites": len(suite_ids),
                "suite_ids": suite_ids,
                "sample_test_cases": total_cases,
            }, f, indent=2)
        print(f"📝 Project info saved to: automation_project_info.json\n")

        return True


def main():
    setup = TestoriaAutomationSetup(API_BASE_URL, ADMIN_USERNAME, ADMIN_PASSWORD)
    success = setup.run()
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
