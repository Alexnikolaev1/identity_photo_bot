"""
Цепочка генераторов изображений с автоматическим fallback.
"""
from services.image_base import BaseImageGenerator
from services.provider_pollinations import PollinationsGenerator
from logger import logger


class ImageGeneratorChain(BaseImageGenerator):
    """Пробует провайдеры по очереди, пока один не вернёт изображение."""

    def __init__(self) -> None:
        self._providers: list[tuple[str, BaseImageGenerator]] = [
            ("Pollinations/Flux", PollinationsGenerator(model="flux", enhance=False)),
            ("Pollinations/Turbo", PollinationsGenerator(model="turbo", enhance=True)),
            ("Pollinations/Flux+enhance", PollinationsGenerator(model="flux", enhance=True)),
        ]

    async def generate(self, prompt: str, width: int, height: int) -> bytes:
        errors: list[str] = []
        for name, provider in self._providers:
            try:
                logger.info(f"Генерация через {name}...")
                return await provider.generate(prompt, width, height)
            except Exception as e:
                msg = f"{name}: {e}"
                logger.warning(msg)
                errors.append(msg)
        raise RuntimeError(" | ".join(errors))
