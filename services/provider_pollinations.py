"""
Реализация генератора изображений через API Pollinations.ai.
"""
import aiohttp
import urllib.parse

from config import settings
from services.image_base import BaseImageGenerator
from logger import logger


class PollinationsGenerator(BaseImageGenerator):
    def __init__(self, model: str = "flux", enhance: bool = False) -> None:
        self.base_url = "https://image.pollinations.ai/p/"
        self.model = model
        self.enhance = enhance

    async def generate(self, prompt: str, width: int, height: int) -> bytes:
        encoded_prompt = urllib.parse.quote(prompt)
        enhance_str = "true" if self.enhance else "false"
        url = (
            f"{self.base_url}{encoded_prompt}"
            f"?width={width}&height={height}&model={self.model}&enhance={enhance_str}"
        )

        logger.info(f"Pollinations [{self.model}] запрос отправлен...")
        timeout = aiohttp.ClientTimeout(total=settings.GENERATION_TIMEOUT)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    error_body = await response.text()
                    raise RuntimeError(
                        f"Pollinations/{self.model} HTTP {response.status}: {error_body[:120]}"
                    )
                data = await response.read()
                if len(data) < 1000:
                    raise RuntimeError(f"Pollinations/{self.model} вернул слишком маленький ответ")
                return data
