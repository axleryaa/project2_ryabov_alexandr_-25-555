## Primitive DB

Консольная мини‑СУБД: таблицы + CRUD‑операции с данными.

### Установка и запуск

- **Установка зависимостей**:

```bash
poetry install
```

- **Запуск (CLI)**:

```bash
poetry run database
```

### Операции с таблицами

- **Создать таблицу**:

```text
create_table <имя_таблицы> <столбец1:тип> <столбец2:тип> ...
```

- **Список таблиц**:

```text
list_tables
```

- **Удалить таблицу** (потребует подтверждение):

```text
drop_table <имя_таблицы>
```

### CRUD‑операции

Правило: **строковые значения всегда в двойных кавычках** `"..."`. Поле `ID` вручную **не вводится** — оно генерируется автоматически.

- **insert**:

```text
insert into <table> values ("<str>", 28, true)
```

- **select (все записи)**:

```text
select from <table>
```

- **select where**:

```text
select from <table> where <column> = <value>
```

- **update**:

```text
update <table> set <column> = <new_value> where <column> = <value>
```

- **delete** (потребует подтверждение):

```text
delete from <table> where <column> = <value>
```

- **info**:

```text
info <table>
```

### Хранение данных

- **Метаданные** (схема таблиц): `db_meta.json`
- **Данные таблиц**: `data/<table>.json` (1 файл на таблицу)

### Декораторы и кэширование

- **Обработка ошибок**: централизована декоратором `handle_db_errors` (перехватывает `KeyError`, `ValueError`, `FileNotFoundError`)
- **Подтверждение опасных действий**: `confirm_action(...)` для `drop_table` и `delete`
- **Замер времени**: `log_time` печатает `Функция <имя> выполнилась за X.XXX секунд.`
- **Кэширование select**: результаты одинаковых запросов кэшируются через замыкание (`create_cacher`)

### Проверка качества

- **Линтер**:

```bash
poetry run ruff check .
```

- **Тесты**:

```bash
poetry run pytest -q
```

- **Покрытие**:

```bash
poetry run pytest --cov=primitive_db --cov-report=term-missing
```

### Demo (asciinema)

Добавьте сюда ссылку на asciinema‑запись с демонстрацией:
- CRUD
- подтверждение `drop_table` / `delete`
- вывод времени `log_time`

