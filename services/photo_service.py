"""
Обновленная бизнес-логика валидации селфи через Face Engine.
"""
import os
from pathlib import Path
from aiogram import Bot
from config import settings
from repositories.user_repository import UserRepository
from utils.face_engine import FaceEngine
from logger import logger

class PhotoService:
    def __init__(self):
        self.user_repo = UserRepository()
        self.face_engine = FaceEngine()

    async def validate_and_save_selfie(self, bot: Bot, user_id: int, file_id: str) -> tuple[bool, str]:
        """
        Скачивает фото, проводит биометрическую валидацию через InsightFace и сохраняет в БД.
        """
        try:
            file = await bot.get_file(file_id)
            if not file.file_path:
                return False, "Не удалось получить доступ к серверам Telegram."

            user_dir = Path(settings.TEMP_PATH) / f"user_{user_id}"
            user_dir.mkdir(parents=True, exist_ok=True)
            dest_path = user_dir / f"{file_id}.jpg"

            # 1. Загрузка файла
            await bot.download_file(file.file_path, destination=dest_path)

            # 2. Нейросетевой анализ геометрии и качества
            is_valid, error_message, face_metric = await self.face_engine.analyze_photo(str(dest_path))

            if not is_valid or face_metric is None:
                # Обязательно зачищаем диск от некорректного файла
                if dest_path.exists():
                    os.remove(dest_path)
                return False, error_message

            # 3. Сохранение в базу проверенных данных
            await self.user_repo.add_user_photo(
                user_id=user_id,
                file_id=file_id,
                file_path=str(dest_path),
                embedding=face_metric.embedding,
                yaw=face_metric.yaw,
                pitch=face_metric.pitch,
                roll=face_metric.roll
            )
            
            current_count = await self.user_repo.get_user_photos_count(user_id)
            logger.info(f"Успешный скоринг лица для user_id {user_id}. Фотографий в базе: {current_count}")
            
            return True, str(dest_path)

        except Exception as e:
            logger.error(f"Сбой пайплайна PhotoService для пользователя {user_id}: {e}", exc_info=True)
            return False, "Критическая ошибка на этапе распознавания лица."