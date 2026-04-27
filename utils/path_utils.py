from pathlib import Path


def get_project_directory(subdir: str = "") -> Path:
    root = Path(__file__).resolve().parent.parent
    if subdir:
        return root / subdir
    return root
