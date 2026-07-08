"""
Кэш промптов и промежуточных данных в БД.
"""
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional

from config import settings
from db.client import DbClient
from logger import logger


class CacheService:
    def _expires_at(self) -> str:
        expires = datetime.now(timezone.utc) + timedelta(seconds=settings.CACHE_TTL_SECONDS)
        return expires.isoformat()

    @staticmethod
    def make_key(prefix: str, value: str) -> str:
        digest = hashlib.sha256(value.encode()).hexdigest()[:16]
        return f"{prefix}:{digest}"

    async def get(self, key: str) -> Optional[str]:
        if DbClient.dialect == "postgres":
            row = await DbClient.fetchone(
                "SELECT data FROM cache WHERE key = ? AND expires_at > NOW()",
                (key,),
            )
        else:
            row = await DbClient.fetchone(
                "SELECT data FROM cache WHERE key = ? AND expires_at > datetime('now')",
                (key,),
            )
        return row["data"] if row else None

    async def set(self, key: str, data: str) -> None:
        expires = self._expires_at()
        if DbClient.dialect == "postgres":
            await DbClient.execute(
                """
                INSERT INTO cache (key, data, expires_at) VALUES (?, ?, ?)
                ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data, expires_at = EXCLUDED.expires_at
                """,
                (key, data, expires),
            )
        else:
            await DbClient.execute(
                """
                INSERT OR REPLACE INTO cache (key, data, expires_at) VALUES (?, ?, ?)
                """,
                (key, data, expires),
            )
        logger.debug(f"Cache set: {key}")

    async def delete(self, key: str) -> None:
        await DbClient.execute("DELETE FROM cache WHERE key = ?", (key,))
