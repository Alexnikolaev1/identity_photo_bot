import asyncio

import pytest

from queue_manager.task_queue import TaskQueue


@pytest.mark.asyncio
async def test_task_queue_serial_execution():
    queue = TaskQueue()
    order = []

    async def job(name: str, delay: float):
        await asyncio.sleep(delay)
        order.append(name)
        return name

    results = await asyncio.gather(
        queue.enqueue(lambda: job("first", 0.05), task_name="first"),
        queue.enqueue(lambda: job("second", 0.01), task_name="second"),
    )

    assert set(results) == {"first", "second"}
    assert order[0] == "first"
    assert queue.total_processed == 2
