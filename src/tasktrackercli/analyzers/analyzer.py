"""Анализатор списка задач"""

from typing import Callable


class TaskBoard:
    """класс-доска задач, хранит список задач и применяет к ним фильтры"""

    def __init__(self, tasks: list[dict]) -> None:
        self._tasks = list(tasks)
        self._history = []

    def __call__(self, filter_func: Callable) -> None:
        self._tasks = filter_func(self._tasks)
        self._history.append(filter_func.__name__)

    def __len__(self) -> int:
        return len(self._tasks)

    def __str__(self) -> str:
        return ", ".join([task["title"] for task in self._tasks[:3]])

    def history(self) -> list[str]:
        """Возвращает историю вызовов функций"""
        return self._history