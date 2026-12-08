"""Декораторы"""
import functools
from typing import Callable, Any


def log_calls(func: Callable) -> Callable:
    """Логирует вызовы функций"""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        parts = []
        if args:
            parts.append(str(args))
        if kwargs:
            parts.append(str(kwargs))
        if parts:
            print(f"[LOG] Вызов '{func.__name__}' с аргументами {', '.join(parts)}")
        else:
            print(f"[LOG] Вызов '{func.__name__}' без аргументов")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
        return result

    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает количество вызовов функций"""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        result = func(*args, **kwargs)
        return result

    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Повторяет вызов функции несколько раз.
    Выбрасывает последнее исключение, если вызов ни разу не был успешным."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
            raise last_exception

        return wrapper

    return decorator