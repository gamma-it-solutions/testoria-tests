from datetime import datetime
from faker import Faker
from api_core.Objects.General.test_case import TestCase, TestStep
from api_core.Enums.test_status import Priority, TestType, CaseStatus


fake = Faker()


class TestCaseBuilder:
    def __init__(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._case = TestCase(
            title=f"Test Case {ts}",
            description=fake.sentence(),
            preconditions="User is logged in",
            steps=[TestStep(step="Navigate to the page", expected="Page is displayed")],
            priority=Priority.MEDIUM.value,
            type=TestType.MANUAL.value,
            status=CaseStatus.ACTIVE.value,
        )

    def with_suite(self, suite_id: int) -> "TestCaseBuilder":
        self._case.suite_id = suite_id
        return self

    def with_title(self, title: str) -> "TestCaseBuilder":
        self._case.title = title
        return self

    def with_priority(self, priority: Priority) -> "TestCaseBuilder":
        self._case.priority = priority.value
        return self

    def with_type(self, test_type: TestType) -> "TestCaseBuilder":
        self._case.type = test_type.value
        return self

    def with_steps(self, steps: list[TestStep]) -> "TestCaseBuilder":
        self._case.steps = steps
        return self

    def with_tags(self, tags: list[str]) -> "TestCaseBuilder":
        self._case.tags = tags
        return self

    def with_automation_id(self, automation_id: str) -> "TestCaseBuilder":
        self._case.automation_id = automation_id
        return self

    def build(self) -> TestCase:
        return self._case
