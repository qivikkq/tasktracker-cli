#!/usr/bin/env bash

cd "$(dirname "$0")/.." || exit 1

echo "=== Структура проекта ==="
find src tests examples data -maxdepth 3 -type d | sort

echo
echo "=== Автоматическое тестирование ==="
python -m unittest discover tests -v

echo
echo "=== Справка ==="
python main.py --help

echo
echo "=== Режим process ==="
python main.py -i data/input.json -o data/output.json -m process --min-priority 4 --status open --days-left 3 -v
echo "Код завершения: $?"
cat data/output.json

echo
echo "=== Режим analyze ==="
python main.py -i data/input.json -m analyze --min-priority 3 --status open

echo
echo "=== Режим stats ==="
python main.py -i data/input.json -m stats

echo
echo "=== Несуществующий файл ==="
python main.py -i data/missing.json
echo "Код завершения: $?"

echo
echo "=== Директория вместо файла ==="
python main.py -i data/
echo "Код завершения: $?"

echo
echo "=== Пустой файл ==="
echo "" > data/empty.json
python main.py -i data/empty.json -m stats
echo "Код завершения: $?"

echo
echo "=== Некорректный JSON ==="
echo "{ broken" > data/invalid.json
python main.py -i data/invalid.json
echo "Код завершения: $?"

echo
echo "=== Некорректная структура данных ==="
echo '{"title": "Task"}' > data/wrong.json
python main.py -i data/wrong.json
echo "Код завершения: $?"

echo
echo "=== Ошибка записи ==="
python main.py -i data/input.json -o data/
echo "Код завершения: $?"

echo
echo "=== Журнал логирования ==="
tail -n 40 data/app.log

echo
echo "=== Ветки и история коммитов ==="
git branch -a
git log --oneline -10