from typing import Optional, List
from api_core.api_client import ApiClient
from api_core.Objects.General.project import Project, TestSuite


class Projects:
    def __init__(self, base_url: str, api_client: ApiClient) -> None:
        self.base_url = base_url
        self.api_client = api_client

    def list_projects(self, page: int = 1, page_size: int = 50, include_archived: bool = False) -> List[Project]:
        params = {"page": page, "page_size": page_size, "include_archived": include_archived}
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/projects", params=params)
        if resp and resp.status_code == 200:
            return [Project.from_dict(p) for p in resp.json().get("items", [])]
        return []

    def get_project(self, project_id: int) -> Optional[Project]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/projects/{project_id}")
        if resp and resp.status_code == 200:
            return Project.from_dict(resp.json())
        return None

    def create_project(self, project: Project) -> Optional[Project]:
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/projects", json=project.to_create_payload())
        if resp and resp.status_code in (200, 201):
            return Project.from_dict(resp.json())
        return None

    def update_project(self, project_id: int, project: Project) -> Optional[Project]:
        resp = self.api_client.send_put(f"{self.base_url}/api/v1/projects/{project_id}", json=project.to_update_payload())
        if resp and resp.status_code == 200:
            return Project.from_dict(resp.json())
        return None

    def delete_project(self, project_id: int) -> bool:
        resp = self.api_client.send_delete(f"{self.base_url}/api/v1/projects/{project_id}")
        return resp is not None and resp.status_code in (200, 204)

    def restore_project(self, project_id: int) -> bool:
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/projects/{project_id}/restore")
        return resp is not None and resp.status_code == 200

    def get_project_stats(self, project_id: int) -> Optional[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/projects/{project_id}/stats")
        return resp.json() if resp and resp.status_code == 200 else None

    # Test Suites (nested under projects)
    def list_suites(self, project_id: int) -> List[TestSuite]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/projects/{project_id}/test-suites")
        if resp and resp.status_code == 200:
            return [TestSuite.from_dict(s) for s in resp.json()]
        return []

    def create_suite(self, project_id: int, suite: TestSuite) -> Optional[TestSuite]:
        resp = self.api_client.send_post(
            f"{self.base_url}/api/v1/projects/{project_id}/test-suites",
            json=suite.to_create_payload(),
        )
        if resp and resp.status_code in (200, 201):
            return TestSuite.from_dict(resp.json())
        return None

    def delete_suite(self, suite_id: int) -> bool:
        resp = self.api_client.send_delete(f"{self.base_url}/api/v1/test-suites/{suite_id}")
        return resp is not None and resp.status_code in (200, 204)
