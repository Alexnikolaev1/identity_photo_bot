"""
Учёт дневных лимитов генерации.
"""
from config import settings
from db.client import DbClient


class UsageService:
    async def get_today_count(self, user_id: int) -> int:
        if DbClient.dialect == "postgres":
            sql = (
                "SELECT COUNT(*) AS cnt FROM sessions "
                "WHERE user_id = ? AND created_at >= CURRENT_DATE"
            )
        else:
            sql = (
                "SELECT COUNT(*) AS cnt FROM sessions "
                "WHERE user_id = ? AND date(created_at) = date('now')"
            )
        value = await DbClient.fetchval(sql, (user_id,))
        return int(value or 0)

    async def can_generate(self, user_id: int) -> tuple[bool, str, int]:
        used = await self.get_today_count(user_id)
        limit = settings.DAILY_GENERATION_LIMIT
        remaining = max(0, limit - used)
        if used >= limit:
            return False, f"Использовано {used}/{limit} генераций сегодня", remaining
        return True, "", remaining

    async def get_stats(self) -> dict:
        users = await DbClient.fetchval("SELECT COUNT(*) AS cnt FROM users")
        photos = await DbClient.fetchval("SELECT COUNT(*) AS cnt FROM user_photos")
        sessions = await DbClient.fetchval("SELECT COUNT(*) AS cnt FROM sessions")
        gallery = await DbClient.fetchval("SELECT COUNT(*) AS cnt FROM gallery")

        if DbClient.dialect == "postgres":
            today_sql = "SELECT COUNT(*) AS cnt FROM sessions WHERE created_at >= CURRENT_DATE"
        else:
            today_sql = (
                "SELECT COUNT(*) AS cnt FROM sessions WHERE date(created_at) = date('now')"
            )
        today = await DbClient.fetchval(today_sql)

        return {
            "users": int(users or 0),
            "photos": int(photos or 0),
            "sessions": int(sessions or 0),
            "gallery": int(gallery or 0),
            "today_generations": int(today or 0),
        }
