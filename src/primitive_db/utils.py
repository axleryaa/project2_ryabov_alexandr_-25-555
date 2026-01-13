from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_metadata(filepath: str) -> dict[str, Any]:
    """Load metadata from JSON file. If file does not exist or is invalid, return empty dict."""
    path = Path(filepath)
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    return data


def save_metadata(filepath: str, data: dict[str, Any]) -> None:
    """Save metadata to JSON file."""
    path = Path(filepath)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
