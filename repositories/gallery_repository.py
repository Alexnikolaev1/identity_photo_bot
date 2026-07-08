"""
Репозиторий сессий генерации и галереи пользователя.
"""
from typing import Any, Dict, List, Optional

from db.client import DbClient


class GalleryRepository:
    async def create_session(self, user_id: int, prompt: str) -> int:
        return await DbClient.execute_insert(
            "INSERT INTO sessions (user_id, prompt) VALUES (?, ?)",
            (user_id, prompt),
        )

    async def add_gallery_item(
        self,
        user_id: int,
        session_id: int,
        image_path: str,
        image_file_id: str = "",
    ) -> int:
        return await DbClient.execute_insert(
            """
            INSERT INTO gallery (user_id, session_id, image_file_id, image_path)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, session_id, image_file_id, image_path),
        )

    async def get_user_gallery(
        self, user_id: int, limit: int = 10, offset: int = 0
    ) -> List[Dict[str, Any]]:
        return await DbClient.fetchall(
            """
            SELECT g.id, g.image_file_id, g.image_path, g.session_id,
                   s.prompt, s.created_at
            FROM gallery g
            JOIN sessions s ON g.session_id = s.id
            WHERE g.user_id = ?
            ORDER BY s.created_at DESC
            LIMIT ? OFFSET ?
            """,
            (user_id, limit, offset),
        )

    async def search_gallery(
        self, user_id: int, query: str, limit: int = 20
    ) -> List[Dict[str, Any]]:
        pattern = f"%{query}%"
        return await DbClient.fetchall(
            """
            SELECT g.id, g.image_file_id, g.image_path, g.session_id,
                   s.prompt, s.created_at
            FROM gallery g
            JOIN sessions s ON g.session_id = s.id
            WHERE g.user_id = ? AND s.prompt ILIKE ?
            ORDER BY s.created_at DESC
            LIMIT ?
            """
            if DbClient.dialect == "postgres"
            else """
            SELECT g.id, g.image_file_id, g.image_path, g.session_id,
                   s.prompt, s.created_at
            FROM gallery g
            JOIN sessions s ON g.session_id = s.id
            WHERE g.user_id = ? AND s.prompt LIKE ?
            ORDER BY s.created_at DESC
            LIMIT ?
            """,
            (user_id, pattern, limit),
        )

    async def get_gallery_count(self, user_id: int) -> int:
        value = await DbClient.fetchval(
            "SELECT COUNT(*) AS cnt FROM gallery WHERE user_id = ?", (user_id,)
        )
        return int(value or 0)

    async def get_gallery_item(self, item_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        return await DbClient.fetchone(
            """
            SELECT g.id, g.image_file_id, g.image_path, g.session_id,
                   s.prompt, s.created_at
            FROM gallery g
            JOIN sessions s ON g.session_id = s.id
            WHERE g.id = ? AND g.user_id = ?
            """,
            (item_id, user_id),
        )
