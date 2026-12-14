"""Анализатор списка задач"""

from typing import Callable

from ..factories import (
    create_status_filter,
    create_deadline_filter
)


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

    def statistics(self) -> dict:
        """Возвращает статистику по текущему списку задач."""
        priorities = [task["priority"] for task in self._tasks]

        return {
            "total": len(self),
            "open": len(create_status_filter("open")(self._tasks)),
            "done": len(create_status_filter("done")(self._tasks)),
            "average_priority": (
                sum(priorities) / len(priorities)
                if priorities else None
            ),
            "overdue": len(create_deadline_filter(0)(self._tasks))
        }