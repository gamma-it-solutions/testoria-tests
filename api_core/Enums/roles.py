from enum import Enum


class UserRole(Enum):
    ADMIN = "admin"
    LEAD = "lead"
    TESTER = "tester"
    READ_ONLY = "read_only"
    NO_ACCESS = "no_access"
