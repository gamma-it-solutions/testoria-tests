import os
from typing import Optional, List
from api_core.api_client import ApiClient
from api_core.Objects.General.test_run import TestRun, TestResult


class TestRuns:
    def __init__(self, base_url: str, api_client: ApiClient) -> None:
        self.base_url = base_url
        self.api_client = api_client

    def list_runs(self, project_id: int, page: int = 1, page_size: int = 50) -> List[TestRun]:
        params = {"page": page, "page_size": page_size}
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/projects/{project_id}/test-runs", params=params)
        if resp and resp.status_code == 200:
            return [TestRun.from_dict(r) for r in resp.json().get("items", [])]
        return []

    def get_run(self, run_id: int) -> Optional[TestRun]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/test-runs/{run_id}")
        if resp and resp.status_code == 200:
            return TestRun.from_dict(resp.json())
        return None

    def create_run(self, project_id: int, run: TestRun) -> Optional[TestRun]:
        resp = self.api_client.send_post(
            f"{self.base_url}/api/v1/projects/{project_id}/test-runs",
            json=run.to_create_payload(),
        )
        if resp and resp.status_code in (200, 201):
            return TestRun.from_dict(resp.json())
        return None

    def update_run(self, run_id: int, run: TestRun) -> Optional[TestRun]:
        resp = self.api_client.send_put(f"{self.base_url}/api/v1/test-runs/{run_id}", json=run.to_create_payload())
        if resp and resp.status_code == 200:
            return TestRun.from_dict(resp.json())
        return None

    def delete_run(self, run_id: int) -> bool:
        resp = self.api_client.send_delete(f"{self.base_url}/api/v1/test-runs/{run_id}")
        return resp is not None and resp.status_code in (200, 204)

    def close_run(self, run_id: int) -> bool:
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/test-runs/{run_id}/close")
        return resp is not None and resp.status_code == 200

    def get_progress(self, run_id: int) -> Optional[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/test-runs/{run_id}/progress")
        return resp.json() if resp and resp.status_code == 200 else None

    def set_run_cases(self, run_id: int, test_case_ids: List[int]) -> bool:
        # The endpoint answers 204, not 200 — checking only for 200 made this
        # return False on every successful call.
        resp = self.api_client.send_put(
            f"{self.base_url}/api/v1/test-runs/{run_id}/cases",
            json={"test_case_ids": test_case_ids},
        )
        return resp is not None and resp.status_code in (200, 204)

    def get_run_with_cases(self, run_id: int) -> Optional[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/test-runs/{run_id}/cases")
        return resp.json() if resp and resp.status_code == 200 else None

    # Test Results
    def list_results(self, run_id: int) -> List[TestResult]:
        # GET /test-runs/{id}/results returns a bare TestResultResponse[], not a paginated envelope.
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/test-runs/{run_id}/results")
        if resp and resp.status_code == 200:
            return [TestResult.from_dict(r) for r in resp.json()]
        return []

    def submit_result(self, run_id: int, result: TestResult) -> Optional[TestResult]:
        resp = self.api_client.send_post(
            f"{self.base_url}/api/v1/test-runs/{run_id}/results",
            json=result.to_create_payload(),
        )
        if resp and resp.status_code in (200, 201):
            return TestResult.from_dict(resp.json())
        return None

    def update_result(self, result_id: int, status: str, comment: str = "") -> Optional[TestResult]:
        payload = {"status": status, "comment": comment}
        resp = self.api_client.send_put(f"{self.base_url}/api/v1/test-results/{result_id}", json=payload)
        if resp and resp.status_code == 200:
            return TestResult.from_dict(resp.json())
        return None

    def get_result_history(self, result_id: int) -> List[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/test-results/{result_id}/history")
        return resp.json() if resp and resp.status_code == 200 else []

    def upload_attachment(self, result_id: int, file_path: str) -> bool:
        # Strip Content-Type so requests can set multipart/form-data boundary automatically
        headers = {k: v for k, v in self.api_client.headers.items() if k.lower() != "content-type"}
        with open(file_path, "rb") as f:
            resp = self.api_client._session.post(
                f"{self.base_url}/api/v1/test-results/{result_id}/attachments",
                files={"file": (os.path.basename(file_path), f, "image/png")},
                headers=headers,
            )
        return resp is not None and resp.status_code in (200, 201)
