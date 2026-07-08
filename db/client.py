"""
Унифицированный асинхронный клиент БД: SQLite (локально) или PostgreSQL (продакшен).
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, Optional

import aiosqlite

from logger import logger

try:
    import asyncpg
except ImportError:
    asyncpg = None  # type: ignore[assignment]


class DbClient:
    _dialect: str = "sqlite"
    _sqlite_path: str = "data/identity.db"
    _database_url: Optional[str] = None
    _pool: Optional["asyncpg.Pool"] = None

    @classmethod
    def configure(cls, *, database_url: Optional[str], sqlite_path: str) -> None:
        if database_url and database_url.startswith(("postgresql://", "postgres://")):
            cls._dialect = "postgres"
            cls._database_url = database_url
            cls._sqlite_path = sqlite_path
            logger.info("БД: PostgreSQL")
        else:
            cls._dialect = "sqlite"
            cls._database_url = None
            cls._sqlite_path = sqlite_path
            logger.info("БД: SQLite")

    @classmethod
    @property
    def dialect(cls) -> str:
        return cls._dialect

    @classmethod
    async def init_pool(cls) -> None:
        if cls._dialect == "postgres":
            if asyncpg is None:
                raise RuntimeError("Установите asyncpg для PostgreSQL: pip install asyncpg")
            cls._pool = await asyncpg.create_pool(cls._database_url, min_size=1, max_size=10)
            logger.info("Пул PostgreSQL инициализирован")

    @classmethod
    async def close(cls) -> None:
        if cls._pool:
            await cls._pool.close()
            cls._pool = None

    @classmethod
    def _convert_placeholders(cls, sql: str) -> str:
        if cls._dialect == "sqlite":
            return sql
        parts = sql.split("?")
        if len(parts) == 1:
            return sql
        result = parts[0]
        for index, part in enumerate(parts[1:], start=1):
            result += f"${index}{part}"
        return result

    @classmethod
    @asynccontextmanager
    async def connection(cls) -> AsyncIterator[Any]:
        if cls._dialect == "postgres":
            assert cls._pool is not None
            async with cls._pool.acquire() as conn:
                yield conn
        else:
            async with aiosqlite.connect(cls._sqlite_path) as conn:
                conn.row_factory = aiosqlite.Row
                yield conn

    @classmethod
    async def executescript(cls, script: str) -> None:
        statements = [s.strip() for s in script.split(";") if s.strip()]
        if cls._dialect == "postgres":
            assert cls._pool is not None
            async with cls._pool.acquire() as conn:
                for statement in statements:
                    await conn.execute(statement)
        else:
            async with aiosqlite.connect(cls._sqlite_path) as conn:
                await conn.executescript(script)
                await conn.commit()

    @classmethod
    async def execute(cls, sql: str, params: tuple = ()) -> None:
        sql = cls._convert_placeholders(sql)
        if cls._dialect == "postgres":
            async with cls.connection() as conn:
                await conn.execute(sql, *params)
        else:
            async with cls.connection() as conn:
                await conn.execute(sql, params)
                await conn.commit()

    @classmethod
    async def fetchone(cls, sql: str, params: tuple = ()) -> Optional[dict]:
        sql = cls._convert_placeholders(sql)
        if cls._dialect == "postgres":
            async with cls.connection() as conn:
                row = await conn.fetchrow(sql, *params)
                return dict(row) if row else None
        async with cls.connection() as conn:
            async with conn.execute(sql, params) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None

    @classmethod
    async def fetchall(cls, sql: str, params: tuple = ()) -> list[dict]:
        sql = cls._convert_placeholders(sql)
        if cls._dialect == "postgres":
            async with cls.connection() as conn:
                rows = await conn.fetch(sql, *params)
                return [dict(row) for row in rows]
        async with cls.connection() as conn:
            async with conn.execute(sql, params) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]

    @classmethod
    async def fetchval(cls, sql: str, params: tuple = ()) -> Any:
        row = await cls.fetchone(sql, params)
        if not row:
            return None
        return next(iter(row.values()))

    @classmethod
    async def execute_insert(cls, sql: str, params: tuple = ()) -> int:
        sql = cls._convert_placeholders(sql)
        if cls._dialect == "postgres":
            if "RETURNING" not in sql.upper():
                sql = sql.rstrip().rstrip(";") + " RETURNING id"
            async with cls.connection() as conn:
                row = await conn.fetchrow(sql, *params)
                return int(row["id"])
        async with cls.connection() as conn:
            cursor = await conn.execute(sql, params)
            await conn.commit()
            return int(cursor.lastrowid)

    @classmethod
    async def execute_delete(cls, sql: str, params: tuple = ()) -> int:
        sql = cls._convert_placeholders(sql)
        if cls._dialect == "postgres":
            async with cls.connection() as conn:
                result = await conn.execute(sql, *params)
                return int(result.split()[-1]) if result else 0
        async with cls.connection() as conn:
            cursor = await conn.execute(sql, params)
            await conn.commit()
            return cursor.rowcount
