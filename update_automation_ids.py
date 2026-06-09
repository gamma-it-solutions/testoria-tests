#!/usr/bin/env python3
"""
Update automation IDs for manual test cases to link them with E2E tests.

Maps manual test cases in Testoria to their corresponding E2E test implementations.
"""

import requests
import os
from dotenv import load_dotenv
import json
import sys
import urllib3

# Suppress SSL warnings
urllib3.disable_warnings()

# Load env
load_dotenv()

API_BASE_URL = os.getenv("FEATURE_API_LINK", "https://api.testoria.gammait.net")
ADMIN_USERNAME = os.getenv("FEATURE_ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("FEATURE_ADMIN_PASSWORD", "Admin123")

# Authenticate
print("Authenticating...")
auth_resp = requests.post(
    f"{API_BASE_URL}/api/v1/auth/login",
    data={
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD,
        "grant_type": "password",
    },
    verify=False,
)

if auth_resp.status_code != 200:
    print(f"❌ Authentication failed: {auth_resp.status_code}")
    sys.exit(1)

token = auth_resp.json().get("access_token")
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

print("✅ Authenticated\n")

# Mapping of test case ID to automation ID
# Format: test_case_id -> automation_id
AUTOMATION_MAPPING = {
    27: "e2e/test_authentication.py::test_auth_001_successful_login",
    28: "e2e/test_authentication.py::test_auth_002_invalid_password",
    29: "e2e/test_authentication.py::test_auth_003_invalid_username",
    30: "e2e/test_authentication.py::test_auth_004_empty_username",
    31: "e2e/test_authentication.py::test_auth_006_logout",
    32: "e2e/test_projects.py::test_proj_001_view_projects_list",  # Similar to USER-001
    33: "e2e/test_projects.py::test_proj_002_create_project",      # Similar to USER-002
    34: "e2e/test_projects.py::test_proj_001_view_projects_list",
    35: "e2e/test_projects.py::test_proj_002_create_project",
    36: "e2e/test_projects.py::test_proj_003_search_projects",
    37: "e2e/test_e2e_workflows.py::test_e2e_001_complete_project_lifecycle",
}

# Fetch all test cases first
project_id = 3
print(f"Fetching test cases from project {project_id}...")
resp = requests.get(
    f"{API_BASE_URL}/api/v1/projects/{project_id}/test-cases",
    headers=headers,
    verify=False,
)

test_cases = resp.json().get("items", [])
print(f"✅ Found {len(test_cases)} test cases\n")

# Update automation IDs
print("Updating automation IDs:\n")
print(f"{'ID':<5} {'Title':<50} {'Automation ID':<60} {'Status':<10}")
print("-" * 130)

updates_made = 0
for tc in test_cases:
    tc_id = tc.get("id")
    title = (tc.get("title") or "")[:45]

    if tc_id not in AUTOMATION_MAPPING:
        print(f"{tc_id:<5} {title:<50} {'(no mapping)':<60} {'⏭️  SKIP':<10}")
        continue

    new_automation_id = AUTOMATION_MAPPING[tc_id]
    current_automation_id = tc.get("automation_id")

    # Skip if already set correctly
    if current_automation_id == new_automation_id:
        print(f"{tc_id:<5} {title:<50} {new_automation_id:<60} {'✅ OK':<10}")
        continue

    # Update the test case
    update_resp = requests.put(
        f"{API_BASE_URL}/api/v1/test-cases/{tc_id}",
        headers=headers,
        json={
            "automation_id": new_automation_id,
        },
        verify=False,
    )

    if update_resp.status_code in (200, 201):
        print(f"{tc_id:<5} {title:<50} {new_automation_id:<60} {'✅ OK':<10}")
        updates_made += 1
    else:
        print(f"{tc_id:<5} {title:<50} {new_automation_id:<60} {'❌ FAIL':<10}")
        print(f"       Error: {update_resp.status_code} - {update_resp.text[:100]}")

print(f"\n{'='*130}")
print(f"✅ Updated {updates_made} test cases with automation IDs")
print(f"\nAutomation mapping complete!")
print(f"\nView results at: https://testoria.gammait.net/projects/{project_id}/test-cases")

