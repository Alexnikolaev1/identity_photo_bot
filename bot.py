"""
Главная точка входа IDENTITY AI.
"""
import asyncio

from config import settings
from core.runner import run
from database import init_database
from db.client import DbClient
from logger import logger
from queue_manager.task_queue import task_queue
from services.model_downloader import ensure_all_models


async def main() -> None:
    logger.info(f"Запуск IDENTITY AI [{settings.ENVIRONMENT}]...")

    await init_database()
    await ensure_all_models()
    task_queue.start()

    try:
        await run()
    finally:
        await DbClient.close()
        logger.info("Инфраструктура остановлена.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Работа IDENTITY AI завершена.")
