"""Консольный интерфейс для работы с задачами"""

import argparse

from typing import Callable

from tasktrackercli.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter
)

from tasktrackercli import TaskPipeline, TaskBoard, __version__

import sys

from pathlib import Path
import json

import logging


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
    filters: list[Callable],
    verbose: bool = False
) -> list[dict]:
    """Обрабатывает задачи с помощью конвейера."""
    if not filters:
        print("Предупреждение: фильтры не заданы. Задачи возвращены без изменений.")
        return tasks

    pipe = TaskPipeline(filters)
    return pipe.process(tasks, verbose)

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
        logging.info(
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
        print("Предупреждение: задачи не найдены.")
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

def setup_logging() -> None:
    """Настраивает запись событий в лог-файл."""
    log_path = Path("data/app.log")
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=log_path,
        filemode="a",
        encoding="utf-8",
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

def main() -> int:
    """Управляет работой программы."""
    setup_logging()
    logging.info(f"Запуск TaskTracker CLI v{__version__}")

    args = parse_args()
    logging.info(f"Аргументы командной строки: {args}")

    try:
        tasks = load_data(Path(args.input))
        logging.info(f"Загружено задач: {len(tasks)}")
    except FileNotFoundError:
        print("Ошибка: Файл не существует")
        logging.error(f"Файл не существует: {args.input}")
        return 1
    except IsADirectoryError:
        print("Ошибка: Вместо файла указана папка")
        logging.error(f"Вместо файла указана папка: {args.input}")
        return 1
    except PermissionError:
        print("Ошибка: Нет прав на чтение")
        logging.error(f"Нет прав на чтение: {args.input}")
        return 1
    except json.JSONDecodeError:
        print("Ошибка: Некорректный JSON")
        logging.error(f"Некорректный JSON: {args.input}")
        return 3
    except ValueError as e:
        print(f"Ошибка структуры данных: {e}")
        logging.error(f"Ошибка структуры данных: {e}")
        return 3
    else:
        if not tasks:
            print("Предупреждение: входной файл не содержит задач")
            logging.warning("Входной файл не содержит задач")

    filters = build_filters(args)

    logging.info(f"Режим работы: {args.mode}")
    logging.info(f"Создано фильтров: {len(filters)}")

    if not filters and args.mode != "stats":
        logging.warning("Фильтры не заданы")

    if args.verbose:
        print("Загружено задач:", len(tasks))
        print("Режим работы:", args.mode)
        print("Количество фильтров:", len(filters))

    if args.mode == "process":
        result = process_tasks(tasks, filters, args.verbose)
        try:
            save_data(Path(args.output), result)
        except PermissionError:
            print("Ошибка: Нет прав на запись")
            logging.error(f"Нет прав на запись: {args.output}")
            return 2
        except IsADirectoryError:
            print("Ошибка: Вместо выходного файла указана папка")
            logging.error(f"Вместо выходного файла указана папка: {args.output}")
            return 2
        except FileExistsError:
            print("Ошибка: На месте создаваемой папки уже существует файл")
            logging.error(f"На месте создаваемой папки уже существует файл: {args.output}")
            return 2
        except NotADirectoryError:
            print("Ошибка: Некорректный путь к выходному файлу")
            logging.error(f"Некорректный путь к выходному файлу: {args.output}")
            return 2
        else:
            print(f"Данные успешно сохранены в файле {args.output}")
            logging.info(f"Результат сохранён: {args.output}")

    elif args.mode == "analyze":
        analyze_tasks(tasks, filters)

    elif args.mode == "stats":
        show_stats(tasks)

    logging.info("Программа успешно завершена")
    return 0

if __name__ == "__main__":
    sys.exit(main())