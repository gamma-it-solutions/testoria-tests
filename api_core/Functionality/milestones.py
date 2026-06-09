from typing import Optional, List
from api_core.api_client import ApiClient
from api_core.Objects.General.milestone import Milestone


class Milestones:
    def __init__(self, base_url: str, api_client: ApiClient) -> None:
        self.base_url = base_url
        self.api_client = api_client

    def list_milestones(self, project_id: int) -> List[Milestone]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/projects/{project_id}/milestones")
        if resp and resp.status_code == 200:
            data = resp.json()
            items = data.get("items", data) if isinstance(data, dict) else data
            return [Milestone.from_dict(m) for m in items]
        return []

    def get_milestone(self, milestone_id: int) -> Optional[Milestone]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/milestones/{milestone_id}")
        if resp and resp.status_code == 200:
            return Milestone.from_dict(resp.json())
        return None

    def create_milestone(self, project_id: int, milestone: Milestone) -> Optional[Milestone]:
        resp = self.api_client.send_post(
            f"{self.base_url}/api/v1/projects/{project_id}/milestones",
            json=milestone.to_create_payload(),
        )
        if resp and resp.status_code in (200, 201):
            return Milestone.from_dict(resp.json())
        return None

    def update_milestone(self, milestone_id: int, milestone: Milestone) -> Optional[Milestone]:
        resp = self.api_client.send_put(
            f"{self.base_url}/api/v1/milestones/{milestone_id}",
            json=milestone.to_update_payload(),
        )
        if resp and resp.status_code == 200:
            return Milestone.from_dict(resp.json())
        return None

    def delete_milestone(self, milestone_id: int) -> bool:
        resp = self.api_client.send_delete(f"{self.base_url}/api/v1/milestones/{milestone_id}")
        return resp is not None and resp.status_code in (200, 204)
