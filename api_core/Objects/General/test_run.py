from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class TestRunConfig:
    environment: str = ""
    build: str = ""

    def to_dict(self) -> dict:
        return {"environment": self.environment, "build": self.build}

    @classmethod
    def from_dict(cls, data: dict) -> "TestRunConfig":
        return cls(environment=data.get("environment", ""), build=data.get("build", ""))


@dataclass
class TestRunProgress:
    passed: int = 0
    failed: int = 0
    blocked: int = 0
    no_run: int = 0
    total: int = 0
    pass_rate: float = 0.0

    @classmethod
    def from_dict(cls, data: dict) -> "TestRunProgress":
        return cls(
            passed=data.get("passed", 0),
            failed=data.get("failed", 0),
            blocked=data.get("blocked", 0),
            no_run=data.get("no_run", 0),
            total=data.get("total", 0),
            pass_rate=data.get("pass_rate", 0.0),
        )


@dataclass
class TestRun:
    id: Optional[int] = None
    project_id: Optional[int] = None
    suite_id: Optional[int] = None
    milestone_id: Optional[int] = None
    assigned_to: Optional[int] = None
    name: str = ""
    status: str = "active"
    config: Optional[TestRunConfig] = None
    progress: Optional[TestRunProgress] = None
    created_at: Optional[str] = None
    completed_at: Optional[str] = None

    def to_create_payload(self) -> dict:
        payload: dict = {"name": self.name}
        if self.suite_id:
            payload["suite_id"] = self.suite_id
        if self.milestone_id:
            payload["milestone_id"] = self.milestone_id
        if self.assigned_to:
            payload["assigned_to"] = self.assigned_to
        if self.config:
            payload["config"] = self.config.to_dict()
        return payload

    @classmethod
    def from_dict(cls, data: dict) -> "TestRun":
        cfg = data.get("config") or {}
        prog = data.get("progress") or {}
        return cls(
            id=data.get("id"),
            project_id=data.get("project_id"),
            suite_id=data.get("suite_id"),
            milestone_id=data.get("milestone_id"),
            assigned_to=data.get("assigned_to"),
            name=data.get("name", ""),
            status=data.get("status", "active"),
            config=TestRunConfig.from_dict(cfg) if cfg else None,
            progress=TestRunProgress.from_dict(prog) if prog else None,
            created_at=data.get("created_at"),
            completed_at=data.get("completed_at"),
        )


@dataclass
class TestResult:
    id: Optional[int] = None
    test_run_id: Optional[int] = None
    test_case_id: Optional[int] = None
    status: str = "no_run"
    comment: str = ""
    defects: List[str] = field(default_factory=list)
    step_results: List[dict] = field(default_factory=list)

    def to_create_payload(self) -> dict:
        return {
            "test_case_id": self.test_case_id,
            "status": self.status,
            "comment": self.comment,
            "defects": self.defects,
            "step_results": self.step_results,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TestResult":
        return cls(
            id=data.get("id"),
            test_run_id=data.get("test_run_id"),
            test_case_id=data.get("test_case_id"),
            status=data.get("status", "no_run"),
            comment=data.get("comment", ""),
            defects=data.get("defects", []),
            step_results=data.get("step_results", []),
        )
