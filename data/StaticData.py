import json
from pathlib import Path
from typing import Optional
from utils.path_utils import get_project_directory


class StaticData:
    """
    Loads pre-created project/user IDs from environment-specific JSON.
    JSON files live in data/StaticData_{ENV}.json.
    """

    def __init__(self, environment: str) -> None:
        self._environment = environment.lower()
        self._json_path = get_project_directory("data") / f"StaticData_{self._environment.upper()}.json"
        if not self._json_path.exists():
            raise FileNotFoundError(f"Static data file not found: {self._json_path}")
        with open(self._json_path) as f:
            self._data = json.load(f)

    @property
    def project_id(self) -> int:
        return self._data["project_default"]["id"]

    @property
    def project_name(self) -> str:
        return self._data["project_default"]["name"]

    @property
    def suite_id(self) -> int:
        return self._data["project_default"]["suite_id"]

    @property
    def automation_project_id(self) -> Optional[int]:
        return self._data.get("project_automation", {}).get("id")

    @property
    def automation_project(self) -> dict:
        return self._data.get("project_automation", {})

    @property
    def automation_test_cases(self) -> dict:
        """Maps pytest node IDs to Testoria test case IDs."""
        return self._data.get("automation_test_cases", {})

    def get(self, key: str) -> dict:
        return self._data.get(key, {})

    def update(self, key: str, value) -> None:
        """Persist a top-level key back to the JSON file on disk."""
        self._data[key] = value
        with open(self._json_path, "w") as f:
            json.dump(self._data, f, indent=2)
