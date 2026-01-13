from __future__ import annotations

from typing import Any

SUPPORTED_TYPES = {"int", "str", "bool"}


def _parse_column_token(token: str) -> tuple[str, str] | None:
    """
    Parse token like 'name:str' -> ('name', 'str').
    Return None if format invalid.
    """
    if ":" not in token:
        return None
    name, col_type = token.split(":", 1)
    name = name.strip()
    col_type = col_type.strip()
    if not name or not col_type:
        return None
    return name, col_type


def create_table(
    metadata: dict[str, Any],
    table_name: str,
    columns: list[str],
) -> dict[str, Any]:
    """
    Create a table with given name and list of columns tokens ['name:str', ...].
    - Auto-adds 'ID:int' at beginning.
    - Validates supported types: int/str/bool.
    - Raises ValueError with user-friendly message on errors.
    """
    tables = metadata.setdefault("tables", {})

    if table_name in tables:
        raise ValueError(f'Ошибка: Таблица "{table_name}" уже существует.')

    parsed_cols: list[dict[str, str]] = []
    seen_names: set[str] = set()

    # auto ID:int first
    parsed_cols.append({"name": "ID", "type": "int"})
    seen_names.add("ID")

    for token in columns:
        parsed = _parse_column_token(token)
        if parsed is None:
            raise ValueError(f'Некорректное значение: "{token}". Попробуйте снова.')

        col_name, col_type = parsed

        if col_type not in SUPPORTED_TYPES:
            raise ValueError(f'Некорректное значение: "{col_type}". Попробуйте снова.')

        if col_name in seen_names:
            raise ValueError(f'Некорректное значение: "{col_name}". Попробуйте снова.')

        seen_names.add(col_name)
        parsed_cols.append({"name": col_name, "type": col_type})

    if len(parsed_cols) == 1:
        # only ID would exist => user provided no columns
        raise ValueError('Некорректное значение: "columns". Попробуйте снова.')

    tables[table_name] = {"columns": parsed_cols}
    return metadata


def drop_table(metadata: dict[str, Any], table_name: str) -> dict[str, Any]:
    """Drop table from metadata. Raises ValueError if not exists."""
    tables = metadata.setdefault("tables", {})

    if table_name not in tables:
        raise ValueError(f'Ошибка: Таблица "{table_name}" не существует.')

    del tables[table_name]
    return metadata


def list_tables(metadata: dict[str, Any]) -> list[str]:
    """Return list of table names (sorted)."""
    tables = metadata.get("tables", {})
    if not isinstance(tables, dict):
        return []
    return sorted(tables.keys())
