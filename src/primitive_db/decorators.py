from __future__ import annotations

import functools
import time
from collections.abc import Callable
from typing import Any, TypeVar

T = TypeVar("T")


def handle_db_errors(func: Callable[..., T]) -> Callable[..., T | None]:
    """
    Декоратор для централизованной обработки ошибок.
    Перехватывает KeyError, ValueError, FileNotFoundError и печатает сообщение.
    На ошибке возвращает None.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T | None:
        try:
            return func(*args, **kwargs)
        except FileNotFoundError:
            print("Ошибка: Файл данных не найден. Возможно, база данных не инициализирована.")
            return None
        except KeyError as e:
            print(f"Ошибка: Таблица или столбец {e!s} не найден.")
            return None
        except ValueError as e:
            print(f"Ошибка валидации: {e}")
            return None
        except Exception as e:  # noqa: BLE001 - по заданию нужна общая ветка
            print(f"Произошла непредвиденная ошибка: {e}")
            return None

    return wrapper


def confirm_action(action_name: str) -> Callable[[Callable[..., T]], Callable[..., T | None]]:
    """
    Фабрика декораторов. Запрашивает подтверждение для опасных операций.
    Если пользователь вводит не 'y' (регистр не важен) — операция отменяется и возвращается None.
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T | None]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T | None:
            answer = input(f'Вы уверены, что хотите выполнить "{action_name}"? [y/n]: ').strip().lower()
            if answer != "y":
                print("Операция отменена.")
                return None
            return func(*args, **kwargs)

        return wrapper

    return decorator


def log_time(func: Callable[..., T]) -> Callable[..., T]:
    """Декоратор: измеряет время выполнения и печатает его в консоль."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T:
        start = time.monotonic()
        try:
            return func(*args, **kwargs)
        finally:
            end = time.monotonic()
            print(f"Функция {func.__name__} выполнилась за {end - start:.3f} секунд.")

    return wrapper


def create_cacher() -> Callable[[Any, Callable[[], T]], T]:
    """
    Возвращает функцию cache_result(key, value_func), которая кэширует результаты по ключу
    в замыкании.
    """
    cache: dict[Any, Any] = {}

    def cache_result(key: Any, value_func: Callable[[], T]) -> T:
        if key in cache:
            return cache[key]
        value = value_func()
        cache[key] = value
        return value

    return cache_result


