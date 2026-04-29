# Testoria – Manual UAT Test Cases
**Platform:** Testoria Test Management Platform
**URL:** https://testoria.gammait.net
**Generated:** 2026-04-28
**Total Test Cases:** 60

---

## Table of Contents
1. [Authentication](#module-1-authentication)
2. [Dashboard](#module-2-dashboard)
3. [Projects](#module-3-projects)
4. [Test Suites](#module-4-test-suites)
5. [Test Cases](#module-5-test-cases)
6. [Test Runs](#module-6-test-runs)
7. [Milestones](#module-7-milestones)
8. [Tags](#module-8-tags)
9. [Reports & Analytics](#module-9-reports--analytics)
10. [User Management](#module-10-user-management)
11. [Notifications](#module-11-notifications)
12. [Project Switcher](#module-12-project-switcher-global)
13. [Keyboard Shortcuts](#module-13-keyboard-shortcuts)
14. [CI Integration](#module-14-ci-integration-badge)

---

## MODULE 1: AUTHENTICATION

---

### TC-AUTH-001: Successful Login with Valid Credentials

**Preconditions:** A valid user account exists in the system.

**Steps:**
1. Navigate to the Testoria login page (https://testoria.gammait.net)
2. Enter a valid username and password
3. Click **[Login]**

**Expected Results:**
- The user is redirected to the Dashboard
- The username is shown in the top-right user menu
- The left navigation sidebar shows: Dashboard, Projects, Test Cases, Test Runs, Reports, Users

> ✅ User is successfully logged in and the Dashboard is displayed

---

### TC-AUTH-002: Failed Login with Invalid Credentials

**Preconditions:** A valid user account exists in the system.

**Steps:**
1. Navigate to the Testoria login page
2. Enter a valid username and an incorrect password
3. Click **[Login]**

**Expected Results:**
- An error message is displayed indicating invalid credentials
- The user remains on the login page
- No navigation occurs

> ✅ Login is rejected and an error message is shown

---

### TC-AUTH-003: Logout Functionality

**Preconditions:** User is logged in.

**Steps:**
1. Login to Testoria as admin user
2. Click on the user avatar / menu in the top-right corner
3. Click **[Logout]**

**Expected Results:**
- The user is redirected to the login page
- The session is ended (navigating to any internal page redirects back to login)

> ✅ User is successfully logged out

---

## MODULE 2: DASHBOARD

---

### TC-DASH-001: Dashboard Overview Displays Correct Data

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to the Dashboard (default landing page)

**Expected Results:**
- Project selector dropdown is visible at top of page
- Pass Rate Trend chart is displayed
- Test run status donut chart is displayed
- "Recent Test Runs" list shows run names, dates, statuses, and pass percentages
- "Quick Actions" section shows: **[Browse Projects]**, **[Create Test Case]**, **[View Reports]**, **[Start New Run]** buttons

> ✅ Dashboard loads correctly with all widgets and recent test runs visible

---

### TC-DASH-002: Quick Action – Browse Projects

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. On the Dashboard, click **[Browse Projects]**

**Expected Results:**
- The user is navigated to the Projects list page
- All existing projects are displayed

> ✅ User is redirected to the Projects page

---

### TC-DASH-003: Quick Action – Create Test Case

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. On the Dashboard, click **[Create Test Case]**

**Expected Results:**
- The "Create New Test Case" modal opens

> ✅ Test case creation modal is displayed

---

### TC-DASH-004: Quick Action – View Reports

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. On the Dashboard, click **[View Reports]**

**Expected Results:**
- The user is navigated to the Reports & Analytics page

> ✅ User is redirected to the Reports page

---

### TC-DASH-005: Quick Action – Start New Run

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. On the Dashboard, click **[Start New Run]**

**Expected Results:**
- The user is navigated to the Create Test Run wizard (Step 0: Basic Information)

> ✅ User is redirected to the Create Test Run page

---

### TC-DASH-006: Dashboard Project Switcher

**Preconditions:** Multiple projects exist in the system.

**Steps:**
1. Login to Testoria as admin user
2. On the Dashboard, click the project selector dropdown at the top
3. Select a different project from the list

**Expected Results:**
- Dashboard data (charts, test run list) refreshes to reflect the selected project

> ✅ Dashboard context changes to the selected project

---

## MODULE 3: PROJECTS

---

### TC-PROJ-001: View Projects List

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to **Projects** via the left sidebar

**Expected Results:**
- A list of projects is displayed with columns: Name, Description, Created date, Actions (edit/delete)
- A "Search projects..." search bar is visible
- A "Show archived" toggle is visible
- A **[+ Create Project]** button is visible in the top-right corner

> ✅ Projects list page is displayed with all expected elements

---

### TC-PROJ-002: Create a New Project

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Projects
3. Click **[+ Create Project]**
4. Enter a project Name and Description in the modal
5. Click **[Create]**

**Expected Results:**
- The new project appears in the projects list
- The project has a correct Created date of today
- A success notification is shown

> ✅ Project is successfully created and listed

---

### TC-PROJ-003: Search for an Existing Project

**Preconditions:** At least one project exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Projects
3. Type an existing project name into the "Search projects..." field

**Expected Results:**
- The list filters in real-time to show only matching projects
- Non-matching projects are hidden

> ✅ Search filters the project list correctly

---

### TC-PROJ-004: Edit a Project

**Preconditions:** At least one project exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Projects
3. Click the edit (pencil) icon next to an existing project
4. Modify the project Name or Description
5. Save changes

**Expected Results:**
- The updated project name/description is reflected in the list
- A success notification is shown

> ✅ Project is successfully updated

---

### TC-PROJ-005: Delete a Project

**Preconditions:** A non-critical project exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Projects
3. Click the delete (bin) icon next to an existing project
4. Confirm the deletion in the confirmation dialog

**Expected Results:**
- The project is removed from the active projects list
- A success notification is shown

> ✅ Project is deleted and no longer listed

---

### TC-PROJ-006: Show Archived Projects

**Preconditions:** At least one archived/deleted project exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Projects
3. Toggle **"Show archived"** on

**Expected Results:**
- Archived/deleted projects are now visible in the list
- Archived projects are visually distinct from active ones

> ✅ Archived projects are displayed when the toggle is enabled

---

### TC-PROJ-007: View Project Details Page

**Preconditions:** At least one project with test cases and runs exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Projects
3. Click on an existing project name

**Expected Results:**
- Project name displayed as page heading
- Stat tiles visible: Test Cases count, Test Runs count, Test Suites count, Pass Rate %
- Project Information card shows Description and Created date
- Buttons visible: **[Test Cases]**, **[New Test Suite]**, **[New Test Run]**

> ✅ Project details page is correctly displayed

---

### TC-PROJ-008: Sort Projects by Name

**Preconditions:** Multiple projects exist.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Projects
3. Click the "Name" column sort arrow once
4. Click again

**Expected Results:**
- Projects are sorted alphabetically A-Z on first click
- Projects are sorted Z-A on second click

> ✅ Column sort works correctly

---

## MODULE 4: TEST SUITES

---

### TC-SUITE-001: Create a New Test Suite within a Project

**Preconditions:** A project exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project
3. Click **[New Test Suite]**
4. Enter a suite name in the dialog
5. Confirm creation

**Expected Results:**
- The new test suite appears in the left panel of the Test Cases view
- The suite is visible in the suite dropdown

> ✅ Test suite is created and visible in the project

---

### TC-SUITE-002: Rename an Existing Test Suite

**Preconditions:** A project with at least one test suite exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases view
3. Find the edit option on an existing suite in the left panel
4. Rename the suite and save

**Expected Results:**
- The updated name is reflected in the left panel
- Test cases already in the suite retain the new parent name

> ✅ Test suite is renamed successfully

---

### TC-SUITE-003: Delete a Test Suite

**Preconditions:** An empty test suite exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases view
3. Find the delete option on an existing empty suite
4. Confirm deletion

**Expected Results:**
- The suite is removed from the left panel
- A success message is shown

> ✅ Test suite is deleted successfully

---

### TC-SUITE-004: Create a Nested Sub-Suite

**Preconditions:** A project with at least one suite exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases view
3. Click **[+ Add Subsection]** within an existing section
4. Enter a sub-suite name and confirm

**Expected Results:**
- The sub-suite appears nested under the parent suite in the left panel
- The sub-suite can be expanded/collapsed

> ✅ Nested sub-suite is created successfully

---

## MODULE 5: TEST CASES

---

### TC-CASE-001: View Test Cases List for a Project

**Preconditions:** A project with test cases exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases page

**Expected Results:**
- Left panel shows the suite tree
- Main area shows test cases organized by suite sections
- Each case shows: ID (e.g. C195), Title, Priority badge, Type, Status columns
- "Search test cases..." search bar is visible
- "Filter by tags" dropdown is visible
- **[+ Add Test Case]** button is visible

> ✅ Test cases list page is displayed with all expected elements

---

### TC-CASE-002: Create a New Test Case

**Preconditions:** A project with at least one suite exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases page
3. Click **[+ Add Test Case]**
4. Fill in the "Create New Test Case" modal:
   - **Title** (required)
   - **Test Suite** (required)
   - **Priority** (Medium/High/Critical/Low)
   - **Type** (Manual/Automated)
   - **Status** (Draft/Active)
   - **Description** (rich text)
   - **Preconditions** (rich text)
5. Click **[+ Add First Step]** and add at least one step (Action + Expected Result)
6. Click **[Create]**

**Expected Results:**
- New test case appears in the list under the selected suite
- Case is assigned an auto-incremented ID (e.g. C196)
- A success notification is shown

> ✅ Test case is created with all fields populated and saved

---

### TC-CASE-003: View Test Case Details

**Preconditions:** At least one test case exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases page
3. Click on a test case ID link (e.g. C195)

**Expected Results:**
- ID and Title in the heading
- Details section: Priority, Type, Status, Automation ID
- Description section
- Preconditions section
- Test Steps section with numbered steps (Action + Expected)
- **[Edit]** and **[Delete]** buttons in the top-right corner

> ✅ Test case detail page is displayed with all fields

---

### TC-CASE-004: Edit an Existing Test Case

**Preconditions:** At least one test case exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a test case's detail page
3. Click **[Edit]**
4. Modify the Title, Description, or a test step
5. Save changes

**Expected Results:**
- Updated values are reflected on the detail page
- A success notification is shown

> ✅ Test case is updated successfully

---

### TC-CASE-005: Delete a Test Case

**Preconditions:** At least one test case exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a test case's detail page
3. Click **[Delete]**
4. Confirm the deletion

**Expected Results:**
- Test case is removed from the list
- Navigating back to the project test cases does not show the deleted case

> ✅ Test case is deleted

---

### TC-CASE-006: Search Test Cases

**Preconditions:** Multiple test cases exist.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases page
3. Type a keyword into "Search test cases..."

**Expected Results:**
- Only test cases with matching titles are shown
- Non-matching cases are hidden

> ✅ Search filters test cases in real-time

---

### TC-CASE-007: Filter Test Cases by Tag

**Preconditions:** Test cases with tags exist.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases page
3. Click "Filter by tags" dropdown
4. Select a tag

**Expected Results:**
- Only test cases with the selected tag are displayed

> ✅ Tag filter works correctly

---

### TC-CASE-008: Add a Test Step to an Existing Test Case

**Preconditions:** An existing test case exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to an existing test case detail page
3. Click **[Edit]**
4. Click **[+ Add First Step]** or add step button
5. Enter an Action and Expected Result
6. Save

**Expected Results:**
- New step appears in the test steps list with a sequential number
- Step shows both Action and Expected Result

> ✅ Test step is added successfully

---

### TC-CASE-009: Import Test Cases from File

**Preconditions:** A valid test case import file (CSV/JSON) is available.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases page
3. Locate the import option
4. Upload the valid test case file
5. Confirm the import

**Expected Results:**
- Test cases are imported and appear in the list
- A success notification with import count is shown
- Imported cases have correct fields mapped

> ✅ Test cases are imported successfully

---

### TC-CASE-010: Export Test Cases

**Preconditions:** A project with test cases exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases page
3. Locate the export option
4. Click Export

**Expected Results:**
- A file is downloaded in the supported format (CSV/JSON)
- The exported file contains all test cases for the project

> ✅ Test cases export file is downloaded

---

## MODULE 6: TEST RUNS

---

### TC-RUN-001: View Test Runs List

**Preconditions:** Test runs exist for the current project.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to **Test Runs** via the left sidebar

**Expected Results:**
- List displays all test runs with columns: Name, Status, Progress bar, Environment, Created date, Actions
- **[+ Create Test Run]** button is visible in the top-right
- Runs are sortable by Name and Created date

> ✅ Test Runs list page is displayed with all expected elements

---

### TC-RUN-002: Create a New Test Run – Step 0: Basic Information

**Preconditions:** A project with test cases exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Test Runs
3. Click **[+ Create Test Run]**

**Expected Results (Step 0 – Basic Information):**
- **Project** (required, dropdown, pre-selected) is displayed
- **Test Run Name** (required, text field) is displayed
- **Environment** (optional, dropdown) is displayed
- **Browser** (optional, dropdown) is displayed
- **Build Number** (optional, text) is displayed
- **[Next →]** button is visible

4. Fill in Test Run Name and click **[Next →]**

> ✅ Wizard advances to Step 1: Select Test Cases

---

### TC-RUN-003: Create a New Test Run – Step 1: Select Test Cases

**Preconditions:** Step 0 completed.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Test Runs > **[+ Create Test Run]**
3. Complete Step 0 and click **[Next →]**

**Expected Results (Step 1 – Select Test Cases):**
- Test suites and cases are listed with checkboxes
- A search/filter option is available
- Cases can be selected individually or by suite
- **[Next →]** and **[Back]** buttons are visible

4. Select at least one test case and click **[Next →]**

> ✅ Wizard advances to Step 2: Review & Create

---

### TC-RUN-004: Create a New Test Run – Step 2: Review & Create

**Preconditions:** Steps 0 and 1 completed.

**Steps:**
1. Login to Testoria as admin user
2. Complete Steps 0 and 1 of the Create Test Run wizard

**Expected Results (Step 2 – Review & Create):**
- Summary shows: run name, project, environment, selected test cases count
- **[Back]** and **[Create]** buttons are visible

3. Click **[Create]**

**Final Expected Results:**
- The test run is created and appears in the Test Runs list with "Active" status
- A success notification is shown

> ✅ Test run is created and listed

---

### TC-RUN-005: View Test Run Detail Page

**Preconditions:** At least one test run exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Test Runs
3. Click on an existing test run

**Expected Results:**
- Run name and status badge (Active/Completed) in heading
- Pass rate % displayed
- Progress bar showing Passed / Failed / Blocked / No Run counts
- Search bar to filter cases within the run
- Status filter dropdown (All Statuses, Passed, Failed, Blocked, No Run)
- Test cases grouped by suite with status indicators
- Buttons: **[Execute Tests]**, **[Edit Run]**, **[Edit Cases]**, **[Delete]**

> ✅ Test run detail page is fully displayed

---

### TC-RUN-006: Execute / Submit a Test Result

**Preconditions:** An active test run with at least one test case exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to an active Test Run
3. Click on a test case in the list

**Expected Results (Right-side panel):**
- Test case title, Suite, Type, Priority are shown
- Tabs visible: "Results & Comments", "History & Context", "Defects"
- A result status selector is available (Passed / Failed / Blocked / No Run)
- A Comment field is available
- An Elapsed time field is available

4. Set the result to **Passed** and add a comment
5. Save the result

**Final Expected Results:**
- Test case status indicator updates to "Passed" (green)
- Progress bar and pass rate % update accordingly

> ✅ Test result is submitted and displayed correctly

---

### TC-RUN-007: Filter Test Results by Status

**Preconditions:** A test run with multiple submitted results exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to an active Test Run with multiple results
3. Click the "All Statuses" dropdown filter
4. Select **"Failed"**

**Expected Results:**
- Only failed test cases are shown in the list

> ✅ Status filter correctly filters test results

---

### TC-RUN-008: Edit a Test Run

**Preconditions:** An active test run exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a test run detail page
3. Click **[Edit Run]**
4. Modify the run name or environment
5. Save

**Expected Results:**
- Updated details are reflected in the run heading and list

> ✅ Test run metadata is updated

---

### TC-RUN-009: Edit Test Cases in an Active Run

**Preconditions:** An active test run exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to an active test run
3. Click **[Edit Cases]**
4. Add or remove test cases from the run
5. Save changes

**Expected Results:**
- Updated case list is reflected in the test run
- Progress counts update accordingly

> ✅ Test run cases are updated

---

### TC-RUN-010: Close / Complete a Test Run

**Preconditions:** An active test run exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Test Runs list
3. Click the three-dot Actions menu next to an active run
4. Select **Close/Complete** and confirm

**Expected Results:**
- Run status changes to "Completed"
- Execute Tests button is disabled or hidden

> ✅ Test run is marked as Completed

---

### TC-RUN-011: Delete a Test Run

**Preconditions:** A test run exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a test run detail page
3. Click **[Delete]**
4. Confirm the deletion

**Expected Results:**
- The run is removed from the Test Runs list
- A success notification is shown

> ✅ Test run is deleted

---

### TC-RUN-012: View Test Result History & Context

**Preconditions:** A test case with previous result submissions exists within a run.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to an active Test Run
3. Click on a test case that has a previous result
4. In the right panel, click the **"History & Context"** tab

**Expected Results:**
- Previous result entries are listed with date, user, and status
- Each history entry is clearly labelled

> ✅ Result history is shown for the test case

---

### TC-RUN-013: Upload Attachment to a Test Result

**Preconditions:** An active test run exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to an active Test Run
3. Click on a test case
4. In the "Results & Comments" tab, find the attachment option
5. Upload a file (screenshot/log)

**Expected Results:**
- The file is attached to the result
- The attachment is visible in the result panel

> ✅ Attachment is uploaded and associated with the test result

---

### TC-RUN-014: Log a Defect from a Test Result (Jira Integration)

**Preconditions:** Jira integration is configured; a failed test result exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to an active Test Run
3. Click on a failed test case
4. Click the **"Defects"** tab in the right panel
5. Click to create a Jira defect

**Expected Results:**
- Defect creation form/dialog appears
- Required fields are present (project, summary, type)
- Submitting creates a linked Jira ticket reference visible in the Defects tab

> ✅ Jira defect is created and linked to the test result

---

## MODULE 7: MILESTONES

---

### TC-MILE-001: Create a Milestone for a Project

**Preconditions:** A project exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project
3. Find the Milestones section
4. Click to create a new milestone
5. Enter milestone name and relevant fields
6. Save

**Expected Results:**
- Milestone is created and visible in the milestones list
- Milestone can be associated with test runs

> ✅ Milestone is created successfully

---

### TC-MILE-002: Edit a Milestone

**Preconditions:** At least one milestone exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to the Milestones section for a project
3. Click edit on an existing milestone
4. Modify the name or dates
5. Save

**Expected Results:**
- Updated milestone is reflected in the list

> ✅ Milestone is updated successfully

---

### TC-MILE-003: Delete a Milestone

**Preconditions:** At least one milestone exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to the Milestones section for a project
3. Click delete on an existing milestone
4. Confirm

**Expected Results:**
- Milestone is removed from the list
- A success notification is shown

> ✅ Milestone is deleted

---

## MODULE 8: TAGS

---

### TC-TAG-001: Create a New Tag

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to the Tags management area
3. Click to create a new tag
4. Enter a tag name and optional colour
5. Save

**Expected Results:**
- Tag is created and appears in the tags list
- Tag is available in the "Filter by tags" dropdown on the Test Cases page

> ✅ Tag is created and available for filtering

---

### TC-TAG-002: Assign a Tag to a Test Case

**Preconditions:** At least one tag and one test case exist.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a project's Test Cases page
3. Open or edit an existing test case
4. Assign an existing tag to the case
5. Save

**Expected Results:**
- Tag is displayed on the test case
- Filtering by that tag on the Test Cases page shows the tagged case

> ✅ Tag is assigned to a test case and filter works

---

## MODULE 9: REPORTS & ANALYTICS

---

### TC-REP-001: View Reports & Analytics Page

**Preconditions:** A project with test runs and results exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to **Reports** via the left sidebar

**Expected Results:**
- Page heading "Reports & Analytics" with active project name
- Summary tiles: Test Cases count, Test Runs count, Test Results count, Overall Pass Rate %
- Pass Rate Trend chart with date range picker
- Priority Distribution bar chart
- Test Type Distribution bar chart
- Automation Coverage donut chart
- Insights & Recommendations section
- **[Export PDF]** and **[Export Excel]** buttons

> ✅ Reports & Analytics page is fully rendered with all charts and data

---

### TC-REP-002: Change Date Range for Pass Rate Trend

**Preconditions:** Reports page is open with data.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Reports
3. Click the date range picker on the Pass Rate Trend chart
4. Select a custom date range (e.g. last 7 days)

**Expected Results:**
- Pass Rate Trend chart data updates to reflect the selected period

> ✅ Chart updates to the selected date range

---

### TC-REP-003: Export Report as PDF

**Preconditions:** Reports page is open with data.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Reports
3. Click **[Export PDF]**

**Expected Results:**
- A PDF file is downloaded to the user's device
- The PDF contains the current project's analytics data

> ✅ PDF report is downloaded

---

### TC-REP-004: Export Report as Excel

**Preconditions:** Reports page is open with data.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Reports
3. Click **[Export Excel]**

**Expected Results:**
- An Excel (.xlsx) file is downloaded
- The file contains metrics and test run data

> ✅ Excel report is downloaded

---

### TC-REP-005: Switch Project Context in Reports

**Preconditions:** Multiple projects with data exist.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Reports
3. Click the project context label/dropdown next to the page heading
4. Select a different project

**Expected Results:**
- All charts and summary tiles refresh to reflect the newly selected project

> ✅ Reports page updates to show data for the selected project

---

### TC-REP-006: View Run-Level Report

**Preconditions:** A completed test run exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Test Runs
3. Click into a completed test run
4. Locate and click to view the run report

**Expected Results:**
- A detailed report of the run is shown including pass/fail/blocked counts per suite
- Individual test case results are listed

> ✅ Run-level report is displayed

---

## MODULE 10: USER MANAGEMENT

---

### TC-USER-001: View User Management List

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to **Users** via the left sidebar

**Expected Results:**
- List of all users shown with columns: Username, Email, Full Name, Role, Status, Created date, Actions
- "Search users..." search bar visible
- "Filter by role" dropdown visible
- Buttons: **[Export CSV]**, **[Export Excel]**, **[Bulk Create]**, **[+ Create User]**

> ✅ User Management page is displayed with all expected elements

---

### TC-USER-002: Create a New User

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Users
3. Click **[+ Create User]**
4. Fill in the "Create New User" modal:
   - **Username** (required)
   - **Email** (required)
   - **Full Name** (optional)
   - **Password** (required)
   - **Role** (Tester / Lead / Admin)
   - **Active** toggle (on/off)
5. Click **[Create]**

**Expected Results:**
- New user appears in the users list with correct role and Active status
- A success notification is shown

> ✅ User is created and listed

---

### TC-USER-003: Search for a User

**Preconditions:** Multiple users exist.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Users
3. Type a username or full name in the "Search users..." field

**Expected Results:**
- The list filters to show only matching users in real-time

> ✅ Search filters the user list correctly

---

### TC-USER-004: Filter Users by Role

**Preconditions:** Users with different roles exist.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Users
3. Click the "Filter by role" dropdown
4. Select a role (e.g. "tester")

**Expected Results:**
- Only users with the selected role are displayed in the list

> ✅ Role filter works correctly

---

### TC-USER-005: Delete a User

**Preconditions:** A non-admin user exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Users
3. Click the delete (bin) icon next to an existing non-admin user
4. Confirm the deletion

**Expected Results:**
- User is removed from the list
- A success notification is shown

> ✅ User is deleted

---

### TC-USER-006: Export Users as CSV

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Users
3. Click **[Export CSV]**

**Expected Results:**
- A CSV file is downloaded
- The file contains all user records with columns: Username, Email, Full Name, Role, Status

> ✅ User list is exported as CSV

---

### TC-USER-007: Export Users as Excel

**Preconditions:** User is logged in as admin.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Users
3. Click **[Export Excel]**

**Expected Results:**
- An Excel file (.xlsx) is downloaded
- The file contains all user records with correct columns

> ✅ User list is exported as Excel

---

### TC-USER-008: Bulk Create Users

**Preconditions:** A valid CSV file with multiple user records is prepared.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to Users
3. Click **[Bulk Create]**
4. Upload a valid CSV file with multiple user records
5. Confirm the bulk import

**Expected Results:**
- All users from the file are created and appear in the list
- A success notification with the import count is shown
- Invalid rows (if any) are flagged with an error message

> ✅ Users are bulk-created from file

---

## MODULE 11: NOTIFICATIONS

---

### TC-NOTIF-001: View Notifications

**Preconditions:** User is logged in; at least one notification exists.

**Steps:**
1. Login to Testoria as admin user
2. Click the bell icon in the top navigation bar

**Expected Results:**
- A notifications dropdown or panel opens
- Recent notifications are listed with a timestamp and brief description
- Notifications include relevant events (e.g. test run completed, user created)

> ✅ Notifications panel opens and displays relevant alerts

---

## MODULE 12: PROJECT SWITCHER (GLOBAL)

---

### TC-SWITCH-001: Switch Active Project via Top Dropdown

**Preconditions:** Multiple projects with data exist.

**Steps:**
1. Login to Testoria as admin user
2. Click the project selector dropdown in the top navigation bar
3. Select a different project from the list

**Expected Results:**
- Active project context changes across the entire application
- Test Cases, Test Runs, and Reports sections now reflect the newly selected project's data

> ✅ Global project context is switched and all pages reflect the new project

---

## MODULE 13: KEYBOARD SHORTCUTS

---

### TC-KB-001: View Keyboard Shortcuts

**Preconditions:** User is logged in.

**Steps:**
1. Login to Testoria as admin user
2. Click the keyboard shortcuts **(?)** icon in the top navigation bar

**Expected Results:**
- A modal or overlay appears listing all available keyboard shortcuts
- Shortcuts are grouped by category

> ✅ Keyboard shortcuts reference is displayed

---

## MODULE 14: CI INTEGRATION (Badge)

---

### TC-CI-001: Access Run Status Badge

**Preconditions:** A completed test run exists.

**Steps:**
1. Login to Testoria as admin user
2. Navigate to a completed Test Run
3. Locate the CI badge option (via run settings or API reference)
4. Copy the badge URL
5. Open the badge URL in a browser

**Expected Results:**
- An SVG badge image is returned
- The badge reflects the correct run status (e.g. "passed" / "failed")

> ✅ CI status badge is accessible and displays correct run status

---

*Total: 60 UAT Test Cases | Modules: 14 | Generated: 2026-04-28*
