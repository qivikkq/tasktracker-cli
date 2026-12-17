import timeit
import json
from pathlib import Path

from tasktrackercli.factories import create_priority_filter

tasks = json.loads(
    Path("data/input.json").read_text(encoding="utf-8")
)

time = timeit.timeit(
    stmt=lambda: create_priority_filter(4)(tasks),
    number=1000
)

print(f"Время 1000 вызовов фильтра: {time:.6f} сек")