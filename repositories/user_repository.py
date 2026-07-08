"""
Репозиторий пользователей и биометрических данных.
"""
from typing import Any, Dict, List, Optional

from db.client import DbClient


class UserRepository:
    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        return await DbClient.fetchone(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        )

    async def create_user(self, user_id: int, name: Optional[str]) -> None:
        if DbClient.dialect == "postgres":
            await DbClient.execute(
                "INSERT INTO users (user_id, name) VALUES (?, ?) ON CONFLICT (user_id) DO NOTHING",
                (user_id, name),
            )
        else:
            await DbClient.execute(
                "INSERT OR IGNORE INTO users (user_id, name) VALUES (?, ?)",
                (user_id, name),
            )

    async def add_user_photo(
        self,
        user_id: int,
        file_id: str,
        file_path: str,
        embedding: bytes,
        yaw: float,
        pitch: float,
        roll: float,
    ) -> None:
        await DbClient.execute(
            """
            INSERT INTO user_photos (user_id, file_id, file_path, embedding, yaw, pitch, roll)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, file_id, file_path, embedding, yaw, pitch, roll),
        )

    async def get_user_photos_count(self, user_id: int) -> int:
        value = await DbClient.fetchval(
            "SELECT COUNT(*) AS cnt FROM user_photos WHERE user_id = ?", (user_id,)
        )
        return int(value or 0)

    async def get_user_photos(self, user_id: int) -> List[Dict[str, Any]]:
        return await DbClient.fetchall(
            "SELECT id, file_id, file_path, yaw, pitch, roll FROM user_photos WHERE user_id = ?",
            (user_id,),
        )

    async def delete_user_photos(self, user_id: int) -> int:
        return await DbClient.execute_delete(
            "DELETE FROM user_photos WHERE user_id = ?", (user_id,)
        )
