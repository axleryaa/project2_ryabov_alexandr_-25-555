from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from primitive_db.constants import DATA_DIR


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

def _table_data_path(table_name: str) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR / f"{table_name}.json"


def load_table_data(table_name: str) -> list[dict[str, Any]]:
    """Load table rows from data/<table_name>.json. If file missing/invalid, return empty list."""
    path = _table_data_path(table_name)
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    return data if isinstance(data, list) else []


def save_table_data(table_name: str, data: list[dict[str, Any]]) -> None:
    """Save table rows to data/<table_name>.json."""
    path = _table_data_path(table_name)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
