from typing import Optional, List
from api_core.api_client import ApiClient
from api_core.Objects.General.test_case import TestCase


class TestCases:
    def __init__(self, base_url: str, api_client: ApiClient) -> None:
        self.base_url = base_url
        self.api_client = api_client

    def list_test_cases(self, project_id: int, suite_id: Optional[int] = None,
                        page: int = 1, page_size: int = 50) -> List[TestCase]:
        params: dict = {"page": page, "page_size": page_size}
        if suite_id:
            params["suite_id"] = suite_id
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/projects/{project_id}/test-cases", params=params)
        if resp and resp.status_code == 200:
            return [TestCase.from_dict(tc) for tc in resp.json().get("items", [])]
        return []

    def get_test_case(self, test_case_id: int) -> Optional[TestCase]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/test-cases/{test_case_id}")
        if resp and resp.status_code == 200:
            return TestCase.from_dict(resp.json())
        return None

    def create_test_case(self, project_id: int, test_case: TestCase) -> Optional[TestCase]:
        resp = self.api_client.send_post(
            f"{self.base_url}/api/v1/projects/{project_id}/test-cases",
            json=test_case.to_create_payload(),
        )
        if resp and resp.status_code in (200, 201):
            return TestCase.from_dict(resp.json())
        return None

    def update_test_case(self, test_case_id: int, test_case: TestCase) -> Optional[TestCase]:
        resp = self.api_client.send_put(
            f"{self.base_url}/api/v1/test-cases/{test_case_id}",
            json=test_case.to_create_payload(),
        )
        if resp and resp.status_code == 200:
            return TestCase.from_dict(resp.json())
        return None

    def delete_test_case(self, test_case_id: int) -> bool:
        resp = self.api_client.send_delete(f"{self.base_url}/api/v1/test-cases/{test_case_id}")
        return resp is not None and resp.status_code in (200, 204)

    def restore_test_case(self, test_case_id: int) -> bool:
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/test-cases/{test_case_id}/restore")
        return resp is not None and resp.status_code == 200

    def list_tags(self) -> List[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/tags")
        return resp.json() if resp and resp.status_code == 200 else []

    def create_tag(self, name: str) -> Optional[dict]:
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/tags", json={"name": name})
        return resp.json() if resp and resp.status_code in (200, 201) else None
