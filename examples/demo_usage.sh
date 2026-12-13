#!/usr/bin/env bash

set -e

echo "=== Справка ==="
python main.py --help

echo "=== Фильтрация по приоритету ==="
python main.py -i data/input.json --min-priority 4

echo "=== Комбинированная фильтрация ==="
python main.py -i data/input.json --min-priority 4 --status open -v

echo "=== Фильтрация по дедлайну ==="
python main.py -i data/input.json --days-left 3

echo "=== Анализ задач ==="
python main.py -i data/input.json -m analyze --status open

echo "=== Статистика ==="
python main.py -i data/input.json -m stats