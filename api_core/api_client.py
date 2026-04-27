import json
import logging
import requests
from requests.exceptions import HTTPError
from typing import Optional


class ApiClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
        self.headers: dict = {}
        self._auth_payload: Optional[dict] = None
        self._session = requests.Session()
        self._session.verify = False

    def perform_request(self, method, url: str, raise_for_status: bool = True, **kwargs):
        headers = kwargs.pop("headers", self.headers)
        try:
            response = self._session.request(method, url, headers=headers, **kwargs)
            if response.status_code == 401 and self._auth_payload and self.refresh_token:
                logging.warning(f"Token expired, refreshing for {url}")
                self._refresh()
                headers["Authorization"] = f"Bearer {self.access_token}"
                response = self._session.request(method, url, headers=headers, **kwargs)
            if raise_for_status:
                response.raise_for_status()
            return response
        except HTTPError as exc:
            logging.error(f"HTTP error calling {url}: {exc}")
            return exc.response

    def _refresh(self) -> None:
        url = f"{self.base_url}/api/v1/auth/refresh"
        resp = self._session.post(url, json={"refresh_token": self.refresh_token}, verify=False)
        if resp.status_code == 200:
            data = resp.json()
            self.access_token = data["access_token"]
            self.refresh_token = data.get("refresh_token", self.refresh_token)
            self.headers = self._make_headers()

    def _make_headers(self) -> dict:
        return {"Authorization": f"Bearer {self.access_token}", "Content-Type": "application/json"}

    def auth(self, username: str, password: str):
        self._auth_payload = {"username": username, "password": password}
        url = f"{self.base_url}/api/v1/auth/login"
        resp = self._session.post(
            url,
            data={"username": username, "password": password, "grant_type": "password"},
            verify=False,
        )
        resp.raise_for_status()
        data = resp.json()
        self.access_token = data["access_token"]
        self.refresh_token = data.get("refresh_token")
        self.headers = self._make_headers()
        return resp

    def send_get(self, endpoint: str, params: Optional[dict] = None):
        return self.perform_request("GET", endpoint, params=params)

    def send_post(self, endpoint: str, json: Optional[dict] = None, data=None, files=None):
        return self.perform_request("POST", endpoint, json=json, data=data, files=files)

    def send_put(self, endpoint: str, json: Optional[dict] = None):
        return self.perform_request("PUT", endpoint, json=json)

    def send_patch(self, endpoint: str, json: Optional[dict] = None):
        return self.perform_request("PATCH", endpoint, json=json)

    def send_delete(self, endpoint: str):
        return self.perform_request("DELETE", endpoint)

    def close(self) -> None:
        self._session.close()
