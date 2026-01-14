from __future__ import annotations

import os
import re
import shlex

import prompt
from prettytable import PrettyTable

from primitive_db.constants import DATA_DIR, META_FILE, PROMPT_TEXT
from primitive_db.core import create_table, delete, drop_table, insert, list_tables, select, update
from primitive_db.decorators import create_cacher
from primitive_db.parser import parse_set_clause, parse_values, parse_where_clause
from primitive_db.utils import load_metadata, load_table_data, save_metadata, save_table_data


METADATA_FILE = META_FILE
_select_cache = create_cacher()


def print_help() -> None:
    """Print help information about available commands."""
    print("\n***Операции с данными***\n")
    print("Функции:")
    print('<command> insert into <имя_таблицы> values ("<str>", 28, true) - создать запись.')
    print("<command> select from <имя_таблицы> where <столбец> = <значение> - прочитать записи по условию.")
    print("<command> select from <имя_таблицы> - прочитать все записи.")
    print(
        "<command> update <имя_таблицы> set <столбец1> = <новое_значение1> where <столбец_условия> = <значение_условия> - обновить запись."
    )
    print("<command> delete from <имя_таблицы> where <столбец> = <значение> - удалить запись.")
    print("<command> info <имя_таблицы> - вывести информацию о таблице.\n")

    print("***Операции с таблицами***\n")
    print("<command> create_table <имя_таблицы> <столбец1:тип> <столбец2:тип> ... - создать таблицу")
    print("<command> list_tables - показать список всех таблиц")
    print("<command> drop_table <имя_таблицы> - удалить таблицу\n")

    print("Общие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")


def _split_command(user_input: str) -> list[str]:
    """Split user input into tokens.

    Args:
        user_input: Raw input string.

    Returns:
        List of tokens.

    Raises:
        ValueError: If shlex parsing fails.
    """
    posix_mode = os.name != "nt"
    return shlex.split(user_input, posix=posix_mode)


def run() -> None:
    """Run the main interactive loop.

    Reads commands from user, executes them and prints results.
    """
    print("***База данных***")
    print_help()

    while True:
        metadata = load_metadata(METADATA_FILE)

        user_input = prompt.string(PROMPT_TEXT).strip()
        if not user_input:
            continue

        try:
            parts = _split_command(user_input)
        except ValueError:
            print('Некорректное значение: "command". Попробуйте снова.')
            continue

        command = parts[0]

        try:
            if command == "exit":
                return

            if command == "help":
                print_help()
                continue

            if command == "list_tables":
                tables = list_tables(metadata)
                if not tables:
                    print("- (пусто)")
                else:
                    for t in tables:
                        print(f"- {t}")
                continue

            if command == "create_table":
                if len(parts) < 3:
                    print('Некорректное значение: "create_table args". Попробуйте снова.')
                    continue

                table_name = parts[1]
                columns = parts[2:]

                metadata = create_table(metadata, table_name, columns)
                if metadata is None:
                    continue
                save_metadata(METADATA_FILE, metadata)

                cols = metadata["tables"][table_name]["columns"]
                cols_str = ", ".join(f'{c["name"]}:{c["type"]}' for c in cols)
                print(f'Таблица "{table_name}" успешно создана со столбцами: {cols_str}')
                continue

            if command == "drop_table":
                if len(parts) != 2:
                    print('Некорректное значение: "drop_table args". Попробуйте снова.')
                    continue

                table_name = parts[1]
                metadata = drop_table(metadata, table_name)
                if metadata is None:
                    continue
                save_metadata(METADATA_FILE, metadata)
                print(f'Таблица "{table_name}" успешно удалена.')
                continue

            m = re.match(r"^\s*insert\s+into\s+(\w+)\s+values\s*\((.*)\)\s*$", user_input, flags=re.IGNORECASE)
            if m:
                table_name = m.group(1)
                values = parse_values(m.group(2))
                table_data = load_table_data(table_name)
                table_data = insert(metadata, table_name, values, table_data)
                if table_data is None:
                    continue
                save_table_data(table_name, table_data)
                new_id = max((row.get("ID", 0) for row in table_data if isinstance(row, dict)), default=0)
                print(f'Запись с ID={new_id} успешно добавлена в таблицу "{table_name}".')
                continue

            m = re.match(r"^\s*select\s+from\s+(\w+)(?:\s+where\s+(.+))?\s*$", user_input, flags=re.IGNORECASE)
            if m:
                table_name = m.group(1)
                where_raw = m.group(2)
                table_data = load_table_data(table_name)
                where_clause = parse_where_clause(where_raw) if where_raw else None
                data_path = DATA_DIR / f"{table_name}.json"
                try:
                    st = data_path.stat()
                    sig = (st.st_mtime_ns, st.st_size)
                except FileNotFoundError:
                    sig = (0, 0)

                cache_key = (table_name, where_raw or "", sig)

                def _compute() -> list[dict]:
                    """Compute select result for caching."""
                    return select(table_data, where_clause) or []

                rows = _select_cache(cache_key, _compute)

                cols = metadata.get("tables", {}).get(table_name, {}).get("columns", [])
                headers = [c.get("name") for c in cols if isinstance(c, dict) and c.get("name")]
                if not headers:
                    raise ValueError(f'Ошибка: Таблица "{table_name}" не существует.')

                if not rows:
                    print("- (пусто)")
                    continue

                pt = PrettyTable()
                pt.field_names = headers
                for r in rows:
                    pt.add_row([r.get(h) for h in headers])
                print(pt)
                continue

            m = re.match(r"^\s*update\s+(\w+)\s+set\s+(.+?)\s+where\s+(.+)\s*$", user_input, flags=re.IGNORECASE)
            if m:
                table_name = m.group(1)
                set_clause = parse_set_clause(m.group(2))
                where_clause = parse_where_clause(m.group(3))

                table_data = load_table_data(table_name)
                matched = select(table_data, where_clause) or []
                ids = [r.get("ID") for r in matched if isinstance(r, dict) and isinstance(r.get("ID"), int)]

                table_data = update(metadata, table_name, table_data, set_clause, where_clause)
                if table_data is None:
                    continue
                save_table_data(table_name, table_data)

                if not ids:
                    print(f'Записи в таблице "{table_name}" по условию не найдены.')
                elif len(ids) == 1:
                    print(f'Запись с ID={ids[0]} в таблице "{table_name}" успешно обновлена.')
                else:
                    ids_str = ", ".join(map(str, ids))
                    print(f'Записи с ID={ids_str} в таблице "{table_name}" успешно обновлены.')
                continue

            m = re.match(r"^\s*delete\s+from\s+(\w+)\s+where\s+(.+)\s*$", user_input, flags=re.IGNORECASE)
            if m:
                table_name = m.group(1)
                where_clause = parse_where_clause(m.group(2))

                table_data = load_table_data(table_name)
                matched = select(table_data, where_clause) or []
                ids = [r.get("ID") for r in matched if isinstance(r, dict) and isinstance(r.get("ID"), int)]

                table_data = delete(metadata, table_name, table_data, where_clause)
                if table_data is None:
                    continue
                save_table_data(table_name, table_data)

                if not ids:
                    print(f'Записи в таблице "{table_name}" по условию не найдены.')
                elif len(ids) == 1:
                    print(f'Запись с ID={ids[0]} успешно удалена из таблицы "{table_name}".')
                else:
                    ids_str = ", ".join(map(str, ids))
                    print(f'Записи с ID={ids_str} успешно удалены из таблицы "{table_name}".')
                continue

            m = re.match(r"^\s*info\s+(\w+)\s*$", user_input, flags=re.IGNORECASE)
            if m:
                table_name = m.group(1)
                cols = metadata.get("tables", {}).get(table_name, {}).get("columns")
                if not isinstance(cols, list):
                    raise ValueError(f'Ошибка: Таблица "{table_name}" не существует.')
                cols_str = ", ".join(f'{c["name"]}:{c["type"]}' for c in cols)
                table_data = load_table_data(table_name)
                print(f"Таблица: {table_name}")
                print(f"Столбцы: {cols_str}")
                print(f"Количество записей: {len(table_data)}")
                continue

            print(f'Функции "{command}" нет. Попробуйте снова.')

        except ValueError as e:
            print(str(e))
