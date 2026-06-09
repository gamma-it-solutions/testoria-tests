from dataclasses import dataclass
from typing import Optional


@dataclass
class Milestone:
    id: Optional[int] = None
    project_id: Optional[int] = None
    name: str = ""
    description: str = ""
    due_date: Optional[str] = None
    status: str = "active"
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_create_payload(self) -> dict:
        payload: dict = {"name": self.name, "description": self.description}
        if self.due_date:
            payload["due_date"] = self.due_date
        return payload

    def to_update_payload(self) -> dict:
        payload: dict = {"name": self.name, "description": self.description}
        if self.due_date:
            payload["due_date"] = self.due_date
        return payload

    @classmethod
    def from_dict(cls, data: dict) -> "Milestone":
        return cls(
            id=data.get("id"),
            project_id=data.get("project_id"),
            name=data.get("name", ""),
            description=data.get("description", ""),
            due_date=data.get("due_date"),
            status=data.get("status", "active"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )
