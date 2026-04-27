from enum import Enum


class ResultStatus(Enum):
    PASSED = "passed"
    FAILED = "failed"
    BLOCKED = "blocked"
    NO_RUN = "no_run"
    SKIPPED = "skipped"
    IN_PROGRESS = "in_progress"


class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TestType(Enum):
    MANUAL = "manual"
    AUTOMATED = "automated"


class CaseStatus(Enum):
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    DRAFT = "draft"


class RunStatus(Enum):
    ACTIVE = "active"
    CLOSED = "closed"
    ARCHIVED = "archived"
