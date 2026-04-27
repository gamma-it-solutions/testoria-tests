from datetime import datetime
from api_core.Objects.General.test_run import TestRun, TestRunConfig


class TestRunBuilder:
    def __init__(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._run = TestRun(
            name=f"Test Run {ts}",
            config=TestRunConfig(),
        )

    def with_name(self, name: str) -> "TestRunBuilder":
        self._run.name = name
        return self

    def with_suite(self, suite_id: int) -> "TestRunBuilder":
        self._run.suite_id = suite_id
        return self

    def with_milestone(self, milestone_id: int) -> "TestRunBuilder":
        self._run.milestone_id = milestone_id
        return self

    def assigned_to(self, user_id: int) -> "TestRunBuilder":
        self._run.assigned_to = user_id
        return self

    def with_environment(self, environment: str) -> "TestRunBuilder":
        if not self._run.config:
            self._run.config = TestRunConfig()
        self._run.config.environment = environment
        return self

    def with_build(self, build: str) -> "TestRunBuilder":
        if not self._run.config:
            self._run.config = TestRunConfig()
        self._run.config.build = build
        return self

    def build(self) -> TestRun:
        return self._run
