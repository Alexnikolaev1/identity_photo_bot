"""
Абстрактный интерфейс для генераторов изображений.
"""
from abc import ABC, abstractmethod

class BaseImageGenerator(ABC):
    @abstractmethod
    async def generate(self, prompt: str, width: int, height: int) -> bytes:
        """
        Принимает текстовый промпт и размеры, возвращает бинарные данные (bytes) изображения.
        """
        pass