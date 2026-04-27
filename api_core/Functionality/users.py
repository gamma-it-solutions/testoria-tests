from typing import Optional, List
from api_core.api_client import ApiClient
from api_core.Objects.General.user import User


class Users:
    def __init__(self, base_url: str, api_client: ApiClient) -> None:
        self.base_url = base_url
        self.api_client = api_client

    def list_users(self, page: int = 1, page_size: int = 50, search: Optional[str] = None) -> List[User]:
        params = {"page": page, "page_size": page_size}
        if search:
            params["search"] = search
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/users", params=params)
        if resp and resp.status_code == 200:
            return [User.from_dict(u) for u in resp.json().get("items", [])]
        return []

    def get_user(self, user_id: int) -> Optional[User]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/users/{user_id}")
        if resp and resp.status_code == 200:
            return User.from_dict(resp.json())
        return None

    def create_user(self, user: User) -> Optional[User]:
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/users", json=user.to_create_payload())
        if resp and resp.status_code in (200, 201):
            return User.from_dict(resp.json())
        return None

    def update_user(self, user_id: int, user: User) -> Optional[User]:
        resp = self.api_client.send_put(f"{self.base_url}/api/v1/users/{user_id}", json=user.to_update_payload())
        if resp and resp.status_code == 200:
            return User.from_dict(resp.json())
        return None

    def delete_user(self, user_id: int) -> bool:
        resp = self.api_client.send_delete(f"{self.base_url}/api/v1/users/{user_id}")
        return resp is not None and resp.status_code in (200, 204)

    def bulk_create_users(self, users: List[User], strict: bool = False) -> Optional[dict]:
        payload = {"users": [u.to_create_payload() for u in users], "strict": strict}
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/users/bulk", json=payload)
        return resp.json() if resp and resp.status_code in (200, 201) else None

    def list_roles(self) -> List[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/roles")
        if resp and resp.status_code == 200:
            return resp.json()
        return []
