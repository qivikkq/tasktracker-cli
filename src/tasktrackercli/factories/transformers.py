"""Фабрики функций"""
from typing import Callable


def create_priority_filter(min_priority: int) -> Callable:
    """Создает фильтр задач по приоритету"""
    def priority_filter(tasks: list[dict]) -> list[dict]:
        result = []
        for task in tasks:
            if task["priority"] >= min_priority:
                result.append(task)
        return result

    return priority_filter


def create_status_filter(status: str) -> Callable:
    """Создает фильтр задач по статусу"""
    def status_filter(tasks: list[dict]) -> list[dict]:
        result = []
        for task in tasks:
            if task["status"] == status:
                result.append(task)
        return result

    return status_filter


def create_deadline_filter(days_left: int) -> Callable:
    """Создает фильтр задачи по количеству оставшихся дней"""
    def deadline_filter(tasks: list[dict]) -> list[dict]:
        result = []
        for task in tasks:
            if task["days_left"] <= days_left:
                result.append(task)
        return result

    return deadline_filter


def create_pipeline(filters: list[Callable]) -> Callable:
    """Применяет к задачам функции из списка слева направо"""
    def pipelines(tasks: list[dict]) -> list[dict]:
        result = tasks
        for filt in filters:
            result = filt(result)
        return result

    return pipelines