"""Консольный интерфейс для работы с задачами"""

import argparse

from typing import Callable

from tasktrackercli.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter
)

from tasktrackercli import TaskPipeline, TaskBoard

import sys

from pathlib import Path
import json


def parse_args() -> argparse.Namespace:
    """Обрабатывает аргументы командной строки"""
    parser = argparse.ArgumentParser(
        description="Фильтрация и анализ задач"
    )

    parser.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="Путь к входному файлу"
    )

    parser.add_argument(
        "--output", "-o",
        type=str,
        default="data/output.json",
        help="Путь к выходному файлу"
    )

    parser.add_argument(
        "--mode", "-m",
        type=str,
        default="process",
        choices=["process", "analyze", "stats"],
        help="Режим работы программы"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Подробный вывод работы программы"
    )

    parser.add_argument(
        "--min-priority",
        type=int,
        default=None,
        help="Минимальный приоритет задачи"
    )

    parser.add_argument(
        "--status",
        type=str,
        default=None,
        help="Статус задачи"
    )

    parser.add_argument(
        "--days-left",
        type=int,
        default=None,
        help="Максимальное количество дней до дедлайна"
    )

    return parser.parse_args()

def build_filters(args: argparse.Namespace) -> list[Callable]:
    """Создаёт список фильтров на основе аргументов."""
    filters = []

    if args.min_priority is not None:
        filters.append(
            create_priority_filter(args.min_priority)
        )

    if args.status is not None:
        filters.append(
            create_status_filter(args.status)
        )

    if args.days_left is not None:
        filters.append(
            create_deadline_filter(args.days_left)
        )

    return filters

def process_tasks(
    tasks: list[dict],
    filters: list[Callable]
) -> list[dict]:
    """Обрабатывает задачи с помощью конвейера."""
    if not filters:
        print("Предупреждение: фильтры не заданы. Задачи возвращены без изменений.")
        return tasks
    pipe = TaskPipeline(filters)
    return pipe.process(tasks)

def analyze_tasks(
    tasks: list[dict],
    filters: list[Callable]
) -> None:
    """Анализирует задачи с помощью TaskBoard."""
    if not filters:
        print("Предупреждение: фильтры не заданы.")
    print("\nРезультаты анализа задач")
    print("-" * 30)
    board = TaskBoard(tasks)
    print("Исходное количество:", len(tasks))
    for f in filters:
        board(f)
    print("После фильтрации:", len(board))
    print("Применённые фильтры:", ", ".join(board.history()))
    print("Задачи:", board)

def show_stats(tasks: list[dict]) -> None:
    """Выводит статистику по задачам."""
    print("\nСтатистика задач")
    print("-" * 30)
    print("Всего задач:", len(tasks))
    print("Открытых задач: ", len(create_status_filter("open")(tasks)))
    print("Выполненных задач:", len(create_status_filter("done")(tasks)))
    if not tasks:
        print("Предупреждение: задачи не найдены. Подсчет среднего приоритета невозможен.")
    else:
        priorities = [task["priority"] for task in tasks]
        print(f"Средний приоритет: {sum(priorities)/len(priorities):.2f}")
    print("Просроченных или со сроком сегодня:", len(create_deadline_filter(0)(tasks)))

def load_data(path: Path) -> list[dict]:
    """Загружает задачи из JSON-файла."""
    text = path.read_text(encoding="utf-8")
    tasks = json.loads(text)
    return tasks

def save_data(path: Path, tasks: list[dict]) -> None:
    """Сохраняет задачи в JSON-файл."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(tasks, ensure_ascii=False, indent=4)
    path.write_text(text, encoding="utf-8")

def main() -> int:
    """Управляет работой программы."""
    args = parse_args()

    tasks = load_data(Path(args.input))

    filters = build_filters(args)

    if args.mode == "process":
        result = process_tasks(tasks, filters)
        save_data(Path(args.output), result)
        print(f"Файл успешно сохранён в {args.output}")

    elif args.mode == "analyze":
        analyze_tasks(tasks, filters)

    elif args.mode == "stats":
        show_stats(tasks)

    return 0

if __name__ == "__main__":
    sys.exit(main())