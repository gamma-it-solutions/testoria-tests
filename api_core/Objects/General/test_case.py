from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class TestStep:
    step: str = ""
    expected: str = ""

    def to_dict(self) -> dict:
        return {"step": self.step, "expected": self.expected}

    @classmethod
    def from_dict(cls, data: dict) -> "TestStep":
        return cls(step=data.get("step", ""), expected=data.get("expected", ""))


@dataclass
class TestCase:
    id: Optional[int] = None
    suite_id: Optional[int] = None
    title: str = ""
    description: str = ""
    preconditions: str = ""
    steps: List[TestStep] = field(default_factory=list)
    priority: str = "medium"
    type: str = "functional"
    status: str = "active"
    tags: List[str] = field(default_factory=list)
    automation_id: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_create_payload(self) -> dict:
        payload = {
            "suite_id": self.suite_id,
            "title": self.title,
            "description": self.description,
            "preconditions": self.preconditions,
            "steps": [s.to_dict() for s in self.steps],
            "priority": self.priority,
            "type": self.type,
            "status": self.status,
            "tags": self.tags,
        }
        if self.automation_id:
            payload["automation_id"] = self.automation_id
        return payload

    @classmethod
    def from_dict(cls, data: dict) -> "TestCase":
        return cls(
            id=data.get("id"),
            suite_id=data.get("suite_id"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            preconditions=data.get("preconditions", ""),
            steps=[TestStep.from_dict(s) for s in data.get("steps", [])],
            priority=data.get("priority", "medium"),
            type=data.get("type", "functional"),
            status=data.get("status", "active"),
            tags=data.get("tags", []),
            automation_id=data.get("automation_id"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )
