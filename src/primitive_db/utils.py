from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from primitive_db.constants import DATA_DIR


def load_metadata(filepath: str) -> dict[str, Any]:
    """Load metadata from JSON file.

    Args:
        filepath: Path to metadata JSON file.

    Returns:
        Parsed metadata dictionary. Returns empty dict if file is missing or invalid.
    """
    path = Path(filepath)
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    return data


def save_metadata(filepath: str, data: dict[str, Any]) -> None:
    """Save metadata to a JSON file.

    Args:
        filepath: Path to metadata JSON file.
        data: Metadata dictionary to save.
    """
    path = Path(filepath)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def _table_data_path(table_name: str) -> Path:
    """Build path to a table data file and ensure the data directory exists.

    Args:
        table_name: Table name (used as filename).

    Returns:
        Path to JSON file with table data.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR / f"{table_name}.json"


def load_table_data(table_name: str) -> list[dict[str, Any]]:
    """Load table rows from data/<table_name>.json.

    Args:
        table_name: Table name.

    Returns:
        List of row dicts. Returns empty list if file is missing or invalid.
    """
    path = _table_data_path(table_name)
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    return data if isinstance(data, list) else []


def save_table_data(table_name: str, data: list[dict[str, Any]]) -> None:
    """Save table rows to data/<table_name>.json.

    Args:
        table_name: Table name.
        data: List of row dicts to persist.
    """
    path = _table_data_path(table_name)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
