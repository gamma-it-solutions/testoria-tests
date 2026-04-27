import json
from pathlib import Path
from utils.path_utils import get_project_directory


class StaticData:
    """
    Loads pre-created project/user IDs from environment-specific JSON.
    JSON files live in data/StaticData_{ENV}.json.
    """

    def __init__(self, environment: str) -> None:
        environment = environment.lower()
        json_path = get_project_directory("data") / f"StaticData_{environment.upper()}.json"
        if not json_path.exists():
            raise FileNotFoundError(f"Static data file not found: {json_path}")
        with open(json_path) as f:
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

    def get(self, key: str) -> dict:
        return self._data.get(key, {})
