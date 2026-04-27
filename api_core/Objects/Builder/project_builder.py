from datetime import datetime
from faker import Faker
from api_core.Objects.General.project import Project, TestSuite

fake = Faker()


class ProjectBuilder:
    def __init__(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._project = Project(
            name=f"Test Project {ts}",
            description=fake.sentence(),
        )

    def with_name(self, name: str) -> "ProjectBuilder":
        self._project.name = name
        return self

    def with_description(self, description: str) -> "ProjectBuilder":
        self._project.description = description
        return self

    def build(self) -> Project:
        return self._project


class TestSuiteBuilder:
    def __init__(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._suite = TestSuite(
            name=f"Suite {ts}",
            description=fake.sentence(),
        )

    def with_name(self, name: str) -> "TestSuiteBuilder":
        self._suite.name = name
        return self

    def with_parent(self, parent_suite_id: int) -> "TestSuiteBuilder":
        self._suite.parent_suite_id = parent_suite_id
        return self

    def build(self) -> TestSuite:
        return self._suite
