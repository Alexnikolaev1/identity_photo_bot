"""
Нейросетевой движок распознавания лиц на базе InsightFace и ONNXRuntime.
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Optional, List, Tuple
import numpy as np
import insightface
from insightface.app import FaceAnalysis

from config import settings
from logger import logger
from utils.image_utils import ImageQualityAnalyzer
from utils.pose_utils import extract_face_pose

@dataclass
class FaceMetric:
    embedding: bytes
    yaw: float
    pitch: float
    roll: float
    bbox: List[int]

class FaceEngine:
    _instance: Optional['FaceEngine'] = None
    _app: Optional[FaceAnalysis] = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(FaceEngine, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self):
        # Ограничиваем пул потоков для синхронных вычислений CV2/InsightFace
        self._executor = ThreadPoolExecutor(max_workers=2)

    def get_app(self) -> FaceAnalysis:
        """Публичный доступ к инициализированному движку InsightFace."""
        return self._lazy_init()

    def _insightface_root(self) -> str:
        """InsightFace сам добавляет подпапку models/ — root = DATA_ROOT."""
        return settings.DATA_ROOT

    def _lazy_init(self) -> FaceAnalysis:
        """Потокобезопасная ленивая инициализация нейросетевых моделей."""
        if self._app is None:
            logger.info("Загрузка нейросетевых моделей InsightFace в память...")
            app = FaceAnalysis(
                name="buffalo_l",
                root=self._insightface_root(),
                providers=["CPUExecutionProvider"],
            )
            app.prepare(ctx_id=0, det_size=(640, 640))
            self._app = app
            logger.info("Модели InsightFace успешно загружены.")
        return self._app

    async def analyze_photo(self, image_path: str) -> Tuple[bool, str, Optional[FaceMetric]]:
        """
        Асинхронно анализирует изображение в пуле потоков.
        Возвращает: (успех, сообщение_ошибки, метрики_лица)
        """
        return await asyncio.get_running_loop().run_in_executor(
            self._executor, self._sync_analyze_photo, image_path
        )

    def _sync_analyze_photo(self, image_path: str) -> Tuple[bool, str, Optional[FaceMetric]]:
        """Внутренний синхронный метод для обработки внутри ThreadPoolExecutor."""
        try:
            # 1. Экспресс-проверка качества файла
            blur_score = ImageQualityAnalyzer.calculate_blur(image_path)
            brightness = ImageQualityAnalyzer.calculate_brightness(image_path)
            
            if blur_score < 70.0:
                return False, f"Фото слишком размыто (Индекс: {blur_score:.1f}). Сделайте более четкий снимок.", None
            if brightness < 45.0 or brightness > 230.0:
                return False, f"Плохое освещение (Индекс: {brightness:.1f}). Избегайте глубоких теней и засветов.", None

            # 2. Детекция лица нейросетью
            import cv2
            img = cv2.imread(image_path)
            if img is None:
                return False, "Файл поврежден или имеет неверный формат.", None

            app = self._lazy_init()
            faces = app.get(img)

            if len(faces) == 0:
                return False, "На фотографии не обнаружено человеческое лицо.", None
            if len(faces) > 1:
                return False, "Обнаружено несколько лиц. На фотографии должен быть только один человек.", None

            face = faces[0]

            if face.normed_embedding is None:
                return False, "Не удалось построить биометрический профиль лица.", None

            yaw, pitch, roll = extract_face_pose(face)

            if face.pose is not None:
                if abs(yaw) > 35.0:
                    return False, "Голова слишком сильно повернута в сторону. Посмотрите прямо в камеру.", None
                if abs(pitch) > 25.0:
                    return False, "Голова слишком сильно наклонена вверх или вниз. Держите камеру на уровне глаз.", None

            # 4. Проверка масштаба лица в кадре
            bbox = face.bbox.astype(int).tolist() # [x1, y1, x2, y2]
            face_width = bbox[2] - bbox[0]
            if face_width < 120:
                return False, "Лицо находится слишком далеко от камеры.", None

            # Успешное прохождение всех фильтров качества
            metric = FaceMetric(
                embedding=face.normed_embedding.tobytes(), # Сериализуем np.ndarray в BLOB
                yaw=float(yaw),
                pitch=float(pitch),
                roll=float(roll),
                bbox=bbox
            )
            return True, "Успешно", metric

        except Exception as e:
            logger.error(f"Критическая ошибка FaceEngine при обработке файла {image_path}: {e}", exc_info=True)
            return False, "Внутренняя ошибка биометрического модуля.", None