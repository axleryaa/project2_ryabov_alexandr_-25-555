"""
Совместимость с требованием задания: `src/decorators.py`.

В проекте основная реализация находится в пакете `primitive_db`, поэтому тут — реэкспорт.
"""

from primitive_db.decorators import confirm_action, create_cacher, handle_db_errors, log_time

__all__ = ["handle_db_errors", "confirm_action", "log_time", "create_cacher"]


