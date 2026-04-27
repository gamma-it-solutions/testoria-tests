from dataclasses import dataclass
from typing import Optional


@dataclass
class Project:
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    is_archived: bool = False
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_create_payload(self) -> dict:
        return {"name": self.name, "description": self.description}

    def to_update_payload(self) -> dict:
        return {"name": self.name, "description": self.description, "is_archived": self.is_archived}

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            description=data.get("description", ""),
            is_archived=data.get("is_archived", False),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )


@dataclass
class TestSuite:
    id: Optional[int] = None
    project_id: Optional[int] = None
    parent_suite_id: Optional[int] = None
    name: str = ""
    description: str = ""
    display_order: int = 0

    def to_create_payload(self) -> dict:
        payload = {"name": self.name, "description": self.description, "display_order": self.display_order}
        if self.parent_suite_id:
            payload["parent_suite_id"] = self.parent_suite_id
        return payload

    @classmethod
    def from_dict(cls, data: dict) -> "TestSuite":
        return cls(
            id=data.get("id"),
            project_id=data.get("project_id"),
            parent_suite_id=data.get("parent_suite_id"),
            name=data.get("name", ""),
            description=data.get("description", ""),
            display_order=data.get("display_order", 0),
        )
