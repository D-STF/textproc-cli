"""Декораторы для логирования, подсчёта вызовов и повторных попыток."""

import functools
from typing import Any, Callable


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор, выводящий в консоль информацию о каждом вызове функции."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        kw_str = f" {kwargs}" if kwargs else ""
        print(f"[LOG] Вызов '{func.__name__}' с аргументами {args}{kw_str}")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
        return result

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор, считающий количество вызовов декорированной функции."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper


def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Декоратор с параметром: повторяет вызов при исключении до times раз."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
            if last_exception is not None:
                raise last_exception
            return None

        return wrapper

    return decorator
