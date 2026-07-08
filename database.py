"""
Инициализация базы данных (SQLite или PostgreSQL).
"""

from config import settings
from db.client import DbClient
from db.schema import POSTGRES_SCHEMA, SQLITE_MIGRATIONS, SQLITE_SCHEMA
from logger import logger


async def init_database() -> None:
    logger.info("Инициализация базы данных...")

    DbClient.configure(
        database_url=settings.DATABASE_URL,
        sqlite_path=settings.DATABASE_PATH,
    )
    await DbClient.init_pool()

    if DbClient.dialect == "postgres":
        await DbClient.executescript(POSTGRES_SCHEMA)
    else:
        await DbClient.executescript(SQLITE_SCHEMA)
        for migration in SQLITE_MIGRATIONS:
            try:
                await DbClient.execute(migration)
            except Exception:
                pass

    logger.info(f"База данных готова ({DbClient.dialect})")
