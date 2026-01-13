from __future__ import annotations

import os
import shlex

import prompt

from primitive_db.core import create_table, drop_table, list_tables
from primitive_db.utils import load_metadata, save_metadata


METADATA_FILE = "db_meta.json"


def print_help() -> None:
    print("\n***Процесс работы с таблицей***")
    print("Функции:")
    print("<command> create_table <имя_таблицы> <столбец1:тип> <столбец2:тип> ... - создать таблицу")
    print("<command> list_tables - показать список всех таблиц")
    print("<command> drop_table <имя_таблицы> - удалить таблицу")
    print("\nОбщие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")


def _split_command(user_input: str) -> list[str]:
    # shlex в Unix-режиме и Windows-режиме ведёт себя по-разному.
    # На Windows безопаснее posix=False.
    posix_mode = os.name != "nt"
    return shlex.split(user_input, posix=posix_mode)


def run() -> None:
    print("***База данных***")
    print_help()

    while True:
        metadata = load_metadata(METADATA_FILE)

        user_input = prompt.string(">>>Введите команду: ").strip()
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
                save_metadata(METADATA_FILE, metadata)

                # печать столбцов как в примере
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
                save_metadata(METADATA_FILE, metadata)
                print(f'Таблица "{table_name}" успешно удалена.')
                continue

            print(f'Функции "{command}" нет. Попробуйте снова.')

        except ValueError as e:
            # Все ожидаемые ошибки core.py идут как ValueError с готовым текстом
            print(str(e))
