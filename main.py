"""Консольный интерфейс для работы с задачами"""

import argparse

from typing import Callable

from tasktrackercli.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter
)

from tasktrackercli import TaskPipeline, TaskBoard, __version__, setup_logging

import sys

from pathlib import Path
import json

import logging

logger = logging.getLogger("tasktrackercli")


def parse_args() -> argparse.Namespace:
    """Обрабатывает аргументы командной строки"""
    parser = argparse.ArgumentParser(
        description="Фильтрация и анализ задач",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Примеры запуска:\n"
            "  python main.py -i data/input.json --min-priority 4\n"
            "  python main.py -i data/input.json -m analyze --status open\n"
            "  python main.py -i data/input.json -m stats"
        )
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
        return tasks

    pipe = TaskPipeline(filters)
    return pipe.process(tasks)

def analyze_tasks(
    tasks: list[dict],
    filters: list[Callable]
) -> None:
    """Анализирует задачи с помощью TaskBoard."""
    print("\nРезультаты анализа задач")
    print("-" * 30)
    board = TaskBoard(tasks)
    print("Исходное количество:", len(tasks))
    for f in filters:
        board(f)
        logger.debug(
            f"Применён фильтр: {f.__name__}. "
            f"Осталось задач: {len(board)}"
        )
    print("После фильтрации:", len(board))
    print("Применённые фильтры:", ", ".join(board.history()))
    print("Задачи:", board)

def show_stats(tasks: list[dict]) -> None:
    """Выводит статистику по задачам."""
    board = TaskBoard(tasks)
    stats = board.statistics()

    print("\nСтатистика задач")
    print("-" * 30)
    print("Всего задач:", stats["total"])
    print("Открытых задач:", stats["open"])
    print("Выполненных задач:", stats["done"])

    if stats["average_priority"] is None:
        logger.warning("Задачи не найдены.")
    else:
        print(f"Средний приоритет: {stats['average_priority']:.2f}")

    print("Просроченных или со сроком сегодня:", stats["overdue"])

def load_data(path: Path) -> list[dict]:
    """Загружает задачи из JSON-файла."""
    text = path.read_text(encoding="utf-8")

    if not text.strip():
        return []

    tasks = json.loads(text)
    validate_data(tasks)
    return tasks

def save_data(path: Path, tasks: list[dict]) -> None:
    """Сохраняет задачи в JSON-файл."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(tasks, ensure_ascii=False, indent=4)
    path.write_text(text, encoding="utf-8")

def validate_data(tasks: list[dict]) -> None:
    """Проверяет структуру и типы данных задач."""
    if not isinstance(tasks, list):
        raise ValueError("Ошибка: Ожидался список")

    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("Ошибка: Каждый элемент списка должен бьть словарём")

        if "title" not in task:
            raise ValueError("Ошибка: Остсутствует название задачи")
        if "priority" not in task:
            raise ValueError("Ошибка: У задаче отсутствует приоритет")
        if "status" not in task:
            raise ValueError("Ошибка: У задачи отсутствует статус")
        if "days_left" not in task:
            raise ValueError("Ошибка: У задачи нет количества оставшихся дней")

        if not isinstance(task["title"], str):
            raise ValueError("Название задачи должно быть строкой")
        if not isinstance(task["priority"], int):
            raise ValueError("Приоритет задачи должен быть целым числом")
        if not isinstance(task["status"], str):
            raise ValueError("Статус задачи должен быть строкой")
        if task["status"] not in ["open", "done"]:
            raise ValueError("Допустимые статусы задачи: open и done")
        if not isinstance(task["days_left"], int):
            raise ValueError("Количество оставшихся дней должно быть целым числом")

def main() -> int:
    """Управляет работой программы."""
    args = parse_args()
    logger = setup_logging(Path("data/app.log"), args.verbose)
    logger.info(f"Запуск TaskTracker CLI v{__version__}")
    logger.debug(f"Аргументы командной строки: {args}")

    try:
        tasks = load_data(Path(args.input))
        logger.info(f"Загружено задач: {len(tasks)}")
    except FileNotFoundError:
        logger.error(f"Файл не существует: {args.input}")
        return 1
    except IsADirectoryError:
        logger.error(f"Вместо файла указана папка: {args.input}")
        return 1
    except PermissionError:
        logger.error(f"Нет прав на чтение: {args.input}")
        return 1
    except json.JSONDecodeError:
        logger.error(f"Некорректный JSON: {args.input}")
        return 3
    except ValueError as e:
        logger.error(f"Ошибка структуры данных: {e}")
        return 3
    else:
        if not tasks:
            logger.warning("Входной файл не содержит задач")

    filters = build_filters(args)

    logger.info(f"Режим работы: {args.mode}")
    logger.info(f"Создано фильтров: {len(filters)}")

    if not filters and args.mode != "stats":
        logger.warning("Фильтры не заданы")

    if args.mode == "process":
        result = process_tasks(tasks, filters)
        try:
            save_data(Path(args.output), result)
        except PermissionError:
            logger.error(f"Нет прав на запись: {args.output}")
            return 2
        except IsADirectoryError:
            logger.error(f"Вместо выходного файла указана папка: {args.output}")
            return 2
        except FileExistsError:
            logger.error(f"На месте создаваемой папки уже существует файл: {args.output}")
            return 2
        except NotADirectoryError:
            logger.error(f"Некорректный путь к выходному файлу: {args.output}")
            return 2
        else:
            logger.info(f"Результат сохранён: {args.output}")

    elif args.mode == "analyze":
        analyze_tasks(tasks, filters)

    elif args.mode == "stats":
        show_stats(tasks)

    logger.info("Программа успешно завершена")
    return 0

if __name__ == "__main__":
    sys.exit(main())