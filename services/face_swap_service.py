"""
Сервис подмены лица на сгенерированном изображении (InsightFace inswapper).
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional, Tuple

import cv2
import numpy as np

from config import settings
from logger import logger
from utils.face_engine import FaceEngine


class FaceSwapService:
    _instance: Optional["FaceSwapService"] = None
    _swapper = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        self._executor = ThreadPoolExecutor(max_workers=1)
        self._face_engine = FaceEngine()
        self._model_path = Path(settings.MODELS_PATH) / settings.FACE_SWAP_MODEL

    @property
    def is_available(self) -> bool:
        return self._model_path.exists()

    def _lazy_init_swapper(self):
        if self._swapper is None:
            if not self.is_available:
                raise FileNotFoundError(
                    f"Модель face swap не найдена: {self._model_path}"
                )
            from insightface.model_zoo import get_model

            logger.info("Загрузка модели face swap (inswapper)...")
            self._swapper = get_model(
                str(self._model_path), providers=["CPUExecutionProvider"]
            )
            logger.info("Модель face swap загружена.")
        return self._swapper

    async def swap_face(
        self, source_image_path: str, target_image_bytes: bytes
    ) -> Tuple[bool, bytes, str]:
        """
        Подменяет лицо на целевом изображении.
        Возвращает: (успех, байты_результата, сообщение)
        """
        if not self.is_available:
            return False, target_image_bytes, "Модель face swap не установлена — возвращено исходное изображение."

        return await asyncio.get_running_loop().run_in_executor(
            self._executor,
            self._sync_swap,
            source_image_path,
            target_image_bytes,
        )

    def _sync_swap(
        self, source_image_path: str, target_image_bytes: bytes
    ) -> Tuple[bool, bytes, str]:
        try:
            source_img = cv2.imread(source_image_path)
            if source_img is None:
                return False, target_image_bytes, "Не удалось прочитать исходное селфи."

            target_arr = np.frombuffer(target_image_bytes, dtype=np.uint8)
            target_img = cv2.imdecode(target_arr, cv2.IMREAD_COLOR)
            if target_img is None:
                return False, target_image_bytes, "Не удалось декодировать сгенерированное изображение."

            app = self._face_engine.get_app()
            source_faces = app.get(source_img)
            target_faces = app.get(target_img)

            if not source_faces:
                return False, target_image_bytes, "На селфи не обнаружено лицо для подмены."
            if not target_faces:
                return False, target_image_bytes, "На сгенерированном изображении не обнаружено лицо."

            source_face = max(source_faces, key=lambda f: (f.bbox[2] - f.bbox[0]))
            target_face = max(target_faces, key=lambda f: (f.bbox[2] - f.bbox[0]))

            swapper = self._lazy_init_swapper()
            result = swapper.get(target_img, target_face, source_face, paste_back=True)

            _, encoded = cv2.imencode(
                ".jpg", result, [cv2.IMWRITE_JPEG_QUALITY, settings.JPEG_QUALITY]
            )
            return True, encoded.tobytes(), "Face swap выполнен успешно."

        except Exception as e:
            logger.error(f"Ошибка face swap: {e}", exc_info=True)
            return False, target_image_bytes, f"Face swap пропущен: {e}"
