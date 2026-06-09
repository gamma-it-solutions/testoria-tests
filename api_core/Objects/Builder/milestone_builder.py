from datetime import datetime, timedelta
from faker import Faker
from api_core.Objects.General.milestone import Milestone


fake = Faker()


class MilestoneBuilder:
    def __init__(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        due = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        self._milestone = Milestone(
            name=f"Milestone {ts}",
            description=fake.sentence(),
            due_date=due,
        )

    def with_name(self, name: str) -> "MilestoneBuilder":
        self._milestone.name = name
        return self

    def with_description(self, description: str) -> "MilestoneBuilder":
        self._milestone.description = description
        return self

    def with_due_date(self, due_date: str) -> "MilestoneBuilder":
        self._milestone.due_date = due_date
        return self

    def build(self) -> Milestone:
        return self._milestone
