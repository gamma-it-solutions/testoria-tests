from typing import Optional
from api_core.api_client import ApiClient


class Reports:
    def __init__(self, base_url: str, api_client: ApiClient) -> None:
        self.base_url = base_url
        self.api_client = api_client

    def get_dashboard(self, project_id: int) -> Optional[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/projects/{project_id}/dashboard")
        return resp.json() if resp and resp.status_code == 200 else None

    def get_run_report(self, run_id: int) -> Optional[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/test-runs/{run_id}/report")
        return resp.json() if resp and resp.status_code == 200 else None

    def get_report_analytics(self, project_id: int, date_from: Optional[str] = None,
                             date_to: Optional[str] = None) -> Optional[dict]:
        params: dict = {}
        if date_from:
            params["date_from"] = date_from
        if date_to:
            params["date_to"] = date_to
        resp = self.api_client.send_get(
            f"{self.base_url}/api/v1/projects/{project_id}/report-analytics", params=params
        )
        return resp.json() if resp and resp.status_code == 200 else None

    def get_project_metrics(self, project_id: int, days: int = 30) -> Optional[dict]:
        resp = self.api_client.send_get(
            f"{self.base_url}/api/v1/projects/{project_id}/metrics", params={"days": days}
        )
        return resp.json() if resp and resp.status_code == 200 else None

    def run_custom_report(self, project_id: int, run_id: Optional[int] = None,
                          status: Optional[list] = None, page: int = 1, page_size: int = 50) -> Optional[dict]:
        payload: dict = {"project_id": project_id, "page": page, "page_size": page_size}
        if run_id:
            payload["run_id"] = run_id
        if status:
            payload["status"] = status if isinstance(status, list) else [status]
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/reports/custom", json=payload)
        return resp.json() if resp and resp.status_code == 200 else None
