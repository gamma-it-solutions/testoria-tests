import os
from datetime import datetime
from faker import Faker
from api_core.Objects.General.user import User
from api_core.Enums.roles import UserRole

fake = Faker()


class UserBuilder:
    def __init__(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        self._user = User(
            username=f"testuser_{ts}",
            email=f"testuser_{ts}@example.com",
            full_name=f"{fake.first_name()} {fake.last_name()}",
            password=os.getenv("DEFAULT_PASSWORD", "Testing_123!"),
            role=UserRole.TESTER.value,
            is_active=True,
        )

    def with_username(self, username: str) -> "UserBuilder":
        self._user.username = username
        return self

    def with_email(self, email: str) -> "UserBuilder":
        self._user.email = email
        return self

    def with_full_name(self, full_name: str) -> "UserBuilder":
        self._user.full_name = full_name
        return self

    def with_password(self, password: str) -> "UserBuilder":
        self._user.password = password
        return self

    def with_role(self, role: UserRole) -> "UserBuilder":
        self._user.role = role.value
        return self

    def as_admin(self) -> "UserBuilder":
        self._user.role = UserRole.ADMIN.value
        return self

    def as_tester(self) -> "UserBuilder":
        self._user.role = UserRole.TESTER.value
        return self

    def as_viewer(self) -> "UserBuilder":
        self._user.role = UserRole.VIEWER.value
        return self

    def inactive(self) -> "UserBuilder":
        self._user.is_active = False
        return self

    def build(self) -> User:
        return self._user
