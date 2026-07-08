"""
Бизнес-логика управления пользователями.
"""
from config import settings
from repositories.user_repository import UserRepository


class UserService:
    def __init__(self) -> None:
        self.user_repo = UserRepository()

    async def is_user_registered(self, user_id: int) -> bool:
        user = await self.user_repo.get_user(user_id)
        if not user:
            return False
        photos_count = await self.user_repo.get_user_photos_count(user_id)
        return photos_count >= settings.MIN_SELFIES
