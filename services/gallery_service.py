"""
Сервис управления галереей сгенерированных образов.
"""
from pathlib import Path
from typing import Any, Dict, List, Union

from aiogram.types import BufferedInputFile, FSInputFile

from config import settings
from logger import logger
from repositories.gallery_repository import GalleryRepository


class GalleryService:
    def __init__(self) -> None:
        self.gallery_repo = GalleryRepository()
        self._gallery_dir = Path(settings.TEMP_PATH) / "gallery"
        self._gallery_dir.mkdir(parents=True, exist_ok=True)

    async def save_generation(
        self,
        user_id: int,
        user_idea: str,
        image_bytes: bytes,
        image_file_id: str = "",
    ) -> int:
        session_id = await self.gallery_repo.create_session(user_id, user_idea)

        user_dir = self._gallery_dir / f"user_{user_id}"
        user_dir.mkdir(parents=True, exist_ok=True)
        image_path = user_dir / f"session_{session_id}.jpg"
        image_path.write_bytes(image_bytes)

        item_id = await self.gallery_repo.add_gallery_item(
            user_id,
            session_id,
            image_path=str(image_path),
            image_file_id=image_file_id,
        )
        logger.info(f"Образ {item_id} сохранён в галерею пользователя {user_id}")
        return item_id

    async def get_gallery_page(
        self, user_id: int, page: int = 0, page_size: int = 5
    ) -> tuple[List[Dict[str, Any]], int]:
        offset = page * page_size
        items = await self.gallery_repo.get_user_gallery(
            user_id, limit=page_size, offset=offset
        )
        total = await self.gallery_repo.get_gallery_count(user_id)
        return items, total

    @staticmethod
    def resolve_photo(item: Dict[str, Any]) -> Union[BufferedInputFile, FSInputFile, str]:
        path = item.get("image_path")
        if path and Path(path).exists():
            return FSInputFile(path)
        return item.get("image_file_id", "")
