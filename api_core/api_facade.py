from typing import Optional
from api_core.api_client import ApiClient
from api_core.Functionality.auth import Auth
from api_core.Functionality.users import Users
from api_core.Functionality.projects import Projects
from api_core.Functionality.test_cases import TestCases
from api_core.Functionality.test_runs import TestRuns
from api_core.Functionality.reports import Reports
from api_core.Functionality.milestones import Milestones
from api_core.Objects.General.user import AuthUser


class ApiFacade:
    def __init__(self, base_url: Optional[str]) -> None:
        self.base_url = base_url.rstrip("/") if base_url else ""
        self.api_client = ApiClient(self.base_url)
        self.auth = Auth(self.base_url, self.api_client)
        self.users = Users(self.base_url, self.api_client)
        self.projects = Projects(self.base_url, self.api_client)
        self.test_cases = TestCases(self.base_url, self.api_client)
        self.test_runs = TestRuns(self.base_url, self.api_client)
        self.reports = Reports(self.base_url, self.api_client)
        self.milestones = Milestones(self.base_url, self.api_client)

    def login(self, user: AuthUser) -> bool:
        try:
            self.api_client.auth(username=user.username, password=user.password)
            return True
        except Exception as exc:
            import logging
            logging.error(f"Login failed for {user.username}: {exc}")
            return False
