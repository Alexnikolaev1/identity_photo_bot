"""
Изолированная очередь задач с ограничением параллелизма.
Защищает GPU/CPU от перегрузки при одновременных запросах генерации.
"""
import asyncio
from typing import Any, Callable, Coroutine, TypeVar

from config import settings
from logger import logger

T = TypeVar("T")


class TaskQueue:
    def __init__(self) -> None:
        self._semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_TASKS)
        self._active_count = 0
        self._total_processed = 0

    def start(self) -> None:
        logger.info(
            f"Очередь задач запущена (макс. параллельных: {settings.MAX_CONCURRENT_TASKS})"
        )

    @property
    def active_count(self) -> int:
        return self._active_count

    @property
    def total_processed(self) -> int:
        return self._total_processed

    async def enqueue(
        self,
        coro_factory: Callable[[], Coroutine[Any, Any, T]],
        *,
        task_name: str = "task",
    ) -> T:
        """Выполняет корутину с учётом лимита параллелизма."""
        if self._active_count >= settings.MAX_CONCURRENT_TASKS:
            logger.info(f"Задача '{task_name}' ожидает в очереди")

        async with self._semaphore:
            self._active_count += 1
            try:
                logger.info(f"Задача '{task_name}' начата")
                result = await coro_factory()
                self._total_processed += 1
                return result
            finally:
                self._active_count -= 1
                logger.info(f"Задача '{task_name}' завершена")


task_queue = TaskQueue()
