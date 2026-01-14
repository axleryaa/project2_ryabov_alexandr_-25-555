from __future__ import annotations

from typing import Any

from primitive_db.decorators import confirm_action, handle_db_errors, log_time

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


@handle_db_errors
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
        raise ValueError('Некорректное значение: "columns". Попробуйте снова.')

    tables[table_name] = {"columns": parsed_cols}
    return metadata


@confirm_action("удаление таблицы")
@handle_db_errors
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


def _get_table_columns(metadata: dict[str, Any], table_name: str) -> list[dict[str, str]]:
    tables = metadata.get("tables", {})
    if not isinstance(tables, dict) or table_name not in tables:
        raise ValueError(f'Ошибка: Таблица "{table_name}" не существует.')
    cols = tables[table_name].get("columns", [])
    if not isinstance(cols, list) or not cols:
        raise ValueError(f'Ошибка: Таблица "{table_name}" повреждена.')
    return cols


def _type_check(expected: str, value: Any) -> bool:
    if expected == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "str":
        return isinstance(value, str)
    if expected == "bool":
        return isinstance(value, bool)
    return False


def _validate_column_exists(columns: list[dict[str, str]], column_name: str) -> dict[str, str]:
    for c in columns:
        if c.get("name") == column_name:
            return c
    raise ValueError(f'Ошибка: Столбец "{column_name}" не существует.')


@handle_db_errors
@log_time
def insert(
    metadata: dict[str, Any],
    table_name: str,
    values: list[Any],
    table_data: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Insert a new row into table_data.
    values should NOT include ID (it is auto-generated).
    """
    columns = _get_table_columns(metadata, table_name)
    user_cols = columns[1:]

    if len(values) != len(user_cols):
        raise ValueError('Некорректное значение: "values". Попробуйте снова.')

    for col_def, v in zip(user_cols, values, strict=True):
        if not _type_check(col_def["type"], v):
            raise ValueError(f'Некорректное значение: "{v}". Попробуйте снова.')

    current_ids = [row.get("ID") for row in table_data if isinstance(row, dict)]
    numeric_ids = [i for i in current_ids if isinstance(i, int) and not isinstance(i, bool)]
    new_id = (max(numeric_ids) + 1) if numeric_ids else 1

    row: dict[str, Any] = {"ID": new_id}
    for col_def, v in zip(user_cols, values, strict=True):
        row[col_def["name"]] = v

    table_data.append(row)
    return table_data


@handle_db_errors
@log_time
def select(table_data: list[dict[str, Any]], where_clause: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Select rows, optionally filtered by a single equality where_clause."""
    if not where_clause:
        return list(table_data)
    (col, expected) = next(iter(where_clause.items()))
    return [row for row in table_data if isinstance(row, dict) and row.get(col) == expected]


@handle_db_errors
def update(
    metadata: dict[str, Any],
    table_name: str,
    table_data: list[dict[str, Any]],
    set_clause: dict[str, Any],
    where_clause: dict[str, Any],
) -> list[dict[str, Any]]:
    """Update rows matching where_clause with values from set_clause."""
    columns = _get_table_columns(metadata, table_name)

    where_col, where_val = next(iter(where_clause.items()))
    where_def = _validate_column_exists(columns, where_col)
    if not _type_check(where_def["type"], where_val):
        raise ValueError(f'Некорректное значение: "{where_val}". Попробуйте снова.')

    for col, val in set_clause.items():
        col_def = _validate_column_exists(columns, col)
        if not _type_check(col_def["type"], val):
            raise ValueError(f'Некорректное значение: "{val}". Попробуйте снова.')

    for row in table_data:
        if not isinstance(row, dict):
            continue
        if row.get(where_col) == where_val:
            for col, val in set_clause.items():
                row[col] = val
    return table_data


@confirm_action("удаление записи")
@handle_db_errors
def delete(
    metadata: dict[str, Any],
    table_name: str,
    table_data: list[dict[str, Any]],
    where_clause: dict[str, Any],
) -> list[dict[str, Any]]:
    """Delete rows matching where_clause."""
    columns = _get_table_columns(metadata, table_name)
    where_col, where_val = next(iter(where_clause.items()))
    where_def = _validate_column_exists(columns, where_col)
    if not _type_check(where_def["type"], where_val):
        raise ValueError(f'Некорректное значение: "{where_val}". Попробуйте снова.')

    return [row for row in table_data if not (isinstance(row, dict) and row.get(where_col) == where_val)]
