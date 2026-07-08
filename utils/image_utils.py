"""
Инструменты компьютерного зрения для первичной оценки качества изображений.
"""
import cv2
import numpy as np
from logger import logger

class ImageQualityAnalyzer:
    @staticmethod
    def calculate_blur(image_path: str) -> float:
        """
        Оценка размытости изображения с помощью дисперсии Лапласиана.
        Чем меньше значение, тем сильнее размыто фото. Норма: > 80.
        """
        try:
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if image is None:
                raise ValueError("Не удалось прочитать файл изображения.")
            
            variance = cv2.Laplacian(image, cv2.CV_64F).var()
            return float(variance)
        except Exception as e:
            logger.error(f"Ошибка при оценке размытости {image_path}: {e}")
            return 0.0

    @staticmethod
    def calculate_brightness(image_path: str) -> float:
        """
        Оценка среднего уровня освещенности изображения (0-255).
        Слишком низкие (< 40) или высокие (> 220) значения сигнализируют о браке.
        """
        try:
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if image is None:
                raise ValueError("Не удалось прочитать файл изображения.")
            
            brightness = np.mean(image)
            return float(brightness)
        except Exception as e:
            logger.error(f"Ошибка при оценке освещенности {image_path}: {e}")
            return 127.0