
# TaskTracker CLI

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white) ![Version](https://img.shields.io/badge/version-1.0.0-orange) ![License](https://img.shields.io/badge/license-MIT-green)

Консольная утилита для фильтрации, анализа и получения статистики по задачам. Разработана в рамках лабораторной работы № 10-12 на основе ЛР № 8.

## Вариант и предметная область

- Вариант ЛР № 8: 8 (Closure_2).
- Предметная область: управление задачами (Task Tracker).
- Тип входных данных: `list[dict]`.
- Формат файла: JSON.

## Выбор формата данных

JSON выбран, поскольку позволяет хранить задачи с несколькими полями в виде списка словарей и поддерживается стандартной библиотекой Python.

## Структура проекта

```text
tasktracker-cli/
├── src/
│   └── tasktrackercli/
│       ├── __init__.py
│       ├── logger.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   ├── test_pipeline.py
│   ├── test_edge_cases.py
│   └── test_cli.py
├── data/
│   └── input.json
├── examples/
│   └── demo_usage.sh
├── debugging/
│   └── баг_для_closure_2.py
├── main.py
├── benchmark.py
├── pyproject.toml
├── requirements.txt
├── README.md
├── REPORT.md
├── REPORT_DEBUGGING.md
├── REPORT_PROFILING.md
├── REPORT_COVERAGE.md
├── .coveragerc
├── LICENSE
└── .gitignore
```

Файлы `data/output.json` и `data/app.log` создаются при работе программы и не отслеживаются Git.


## Установка

Требования: Python 3.9+ и Git. Внешние зависимости для работы утилиты отсутствуют.

```bash
git clone -b lab12 https://github.com/qivikkq/tasktracker-cli.git
cd tasktracker-cli
python -m pip install -r requirements.txt
```


## Примеры запуска

Все команды выполняются из корня проекта.

Просмотр справки:

```bash
python main.py --help
```

Фильтрация по приоритету с сохранением результата в `data/output.json`:

```bash
python main.py -i data/input.json --min-priority 4
```

Комбинированная фильтрация по приоритету и статусу с подробным выводом:

```bash
python main.py -i data/input.json --min-priority 4 --status open -v
```

Фильтрация по сроку выполнения:

```bash
python main.py -i data/input.json --days-left 3
```

Анализ задач с выводом истории фильтрации:

```bash
python main.py -i data/input.json -m analyze --status open
```

Получение статистики:

```bash
python main.py -i data/input.json -m stats
```

## Формат входного файла

Пример данных в `data/input.json`:

```json
[
    {
        "title": "Презентация по ОРГ",
        "priority": 5,
        "status": "open",
        "days_left": 1
    },
    {
        "title": "Дз по алгосам",
        "priority": 4,
        "status": "done",
        "days_left": 0
    }
]
```

| Поле | Тип | Описание |
|---|---|---|
| `title` | `str` | Название задачи |
| `priority` | `int` | Приоритет |
| `status` | `str` | Статус: `open` или `done` |
| `days_left` | `int` | Количество дней до дедлайна |

## Аргументы CLI

| Аргумент | Тип | Обязательный | По умолчанию | Назначение |
|---|---|---|---|---|
| `--input`, `-i` | `str` | Да | — | Входной файл |
| `--output`, `-o` | `str` | Нет | `data/output.json` | Выходной файл |
| `--mode`, `-m` | `str` | Нет | `process` | Режим: `process`, `analyze`, `stats` |
| `--verbose`, `-v` | Флаг | Нет | `False` | Подробный вывод |
| `--min-priority` | `int` | Нет | `None` | Минимальный приоритет |
| `--status` | `str` | Нет | `None` | Статус задачи |
| `--days-left` | `int` | Нет | `None` | Максимальное количество дней до дедлайна |
| `--help`, `-h` | Флаг | Нет | — | Справка |

### Режимы работы

- `process` - фильтрация через `TaskPipeline` и сохранение результата в JSON.
- `analyze` - фильтрация через `TaskBoard`, вывод количества задач и истории операций.
- `stats` - статистика исходного списка без применения пользовательских фильтров: общее количество задач, количество открытых и выполненных задач, средний приоритет, количество задач с `days_left <= 0` (включая выполненные).

В режимах `process` и `analyze` при отсутствии фильтров выводится предупреждение, данные не изменяются.

## Тестирование

Для модульного тестирования используется pytest.

Запуск всех тестов:

```bash
pytest tests/ -v
```

Тесты проверяют фабрики фильтров, декораторы, классы TaskBoard
и TaskPipeline, граничные случаи, обработку исключений,
консольный интерфейс и логирование.

Используются фикстуры, параметризация и pytest.raises.

## Покрытие кода

Для измерения покрытия используется coverage.

```bash
coverage run -m pytest tests/ -v
coverage report -m
coverage html
```

Общее покрытие кода — **90%**.

[Отчёт о покрытии кода](REPORT_COVERAGE.md)

## Логирование

Для логирования используется модуль `logging`.

Сообщения записываются в консоль и в файл `data/app.log`.
Используются четыре уровня логирования: DEBUG, INFO, WARNING и ERROR.
По умолчанию в консоли отображаются сообщения уровня INFO и выше.
При использовании флага `--verbose` (`-v`) отображаются также сообщения уровня DEBUG.

## Отладка

В ходе лабораторной работы с помощью отладчика PyCharm были найдены и исправлены 7 ошибок.

[Отчёт по отладке](REPORT_DEBUGGING.md)


## Профилирование

Для исследования производительности использовались модули
`cProfile`, `pstats` и `timeit`.

Запуск профилирования через cProfile:

```bash
python -m cProfile -s cumulative main.py -i data/input.json --mode process
```

Запуск микробенчмарка через timeit:

```bash
python benchmark.py
```

[Отчёт по профилированию](REPORT_PROFILING.md)


## Автор

- Студент: **Ладыгина Елизавета**.
- Группа: **ИТ-3**.
- Репозиторий: https://github.com/qivikkq/tasktracker-cli
