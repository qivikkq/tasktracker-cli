"""Конвейер фильтров"""

from typing import Callable, Iterator

import logging


class TaskPipeline:
    """класс-конвейер, принимает список фильтров
     и применяет их к задачам последовательно"""

    def __init__(self, pipe: list[Callable]) -> None:
        self._pipe = list(pipe)

    def process(
            self,
            tasks: list[dict],
            verbose: bool = True
    ) -> list[dict]:
        """Последовательно применяет фильтры к задачам."""
        result = list(tasks)

        for filt in self._pipe:
            result = filt(result)

            logging.info(
                f"Применён фильтр: {filt.__name__}. "
                f"Осталось задач: {len(result)}"
            )

            if verbose:
                print("Применён фильтр:", filt.__name__)
                print("Осталось задач:", len(result))

        return result

    def __len__(self) -> int:
        return len(self._pipe)

    def __iter__(self) -> Iterator[Callable]:
        return iter(self._pipe)