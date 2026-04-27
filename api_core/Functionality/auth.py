from typing import Optional
from api_core.api_client import ApiClient


class Auth:
    def __init__(self, base_url: str, api_client: ApiClient) -> None:
        self.base_url = base_url
        self.api_client = api_client

    def me(self) -> Optional[dict]:
        resp = self.api_client.send_get(f"{self.base_url}/api/v1/auth/me")
        return resp.json() if resp and resp.status_code == 200 else None

    def logout(self) -> bool:
        resp = self.api_client.send_post(f"{self.base_url}/api/v1/auth/logout")
        return resp is not None and resp.status_code == 200
