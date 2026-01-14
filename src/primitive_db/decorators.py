from __future__ import annotations

import functools
import time
from collections.abc import Callable
from typing import Any, TypeVar

T = TypeVar("T")


def handle_db_errors(func: Callable[..., T]) -> Callable[..., T | None]:
    """Handle common DB errors for a function.

    Wraps a callable into a try/except block and prints user-friendly messages.
    On handled errors returns None.

    Args:
        func: Function to wrap.

    Returns:
        Wrapped function that returns original result or None on handled errors.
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
        except Exception as e:  # noqa: BLE001
            print(f"Произошла непредвиденная ошибка: {e}")
            return None

    return wrapper


def confirm_action(action_name: str) -> Callable[[Callable[..., T]], Callable[..., T | None]]:
    """Create a decorator that asks user confirmation before calling a function.

    Args:
        action_name: Human readable action name shown in prompt.

    Returns:
        Decorator that returns None when user cancels action (anything except "y").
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
    """Measure function execution time and print it.

    Args:
        func: Function to wrap.

    Returns:
        Wrapped function with the same return value.
    """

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
    """Create a closure-based cacher.

    Returns:
        Function cache_result(key, value_func) that caches computed values by key.
    """
    cache: dict[Any, Any] = {}

    def cache_result(key: Any, value_func: Callable[[], T]) -> T:
        """Get cached value for key or compute and store it.

        Args:
            key: Cache key.
            value_func: Function to compute value when key is missing.

        Returns:
            Cached or computed value.
        """
        if key in cache:
            return cache[key]
        value = value_func()
        cache[key] = value
        return value

    return cache_result


