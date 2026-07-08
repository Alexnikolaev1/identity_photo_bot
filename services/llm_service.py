"""
Сервис взаимодействия с Google Gemini + кэш промптов.
"""
import google.generativeai as genai

from config import settings
from logger import logger
from services.cache_service import CacheService

SYSTEM_INSTRUCTION = (
    "You are an expert prompt engineer for text-to-image AI models (Flux, Stable Diffusion XL).\n"
    "Your task is to take a user's creative idea (potentially in Russian or English) and expand it into "
    "a highly detailed, cinematic prompt in English.\n"
    "Rules:\n"
    "1. Output ONLY the final expanded prompt. No explanations, no markdown formatting like 'Prompt:', just raw text.\n"
    "2. Ensure the prompt describes a single person as the central subject (to match future face swap).\n"
    "3. Add professional lighting terms (cinematic lighting, volumetric smoke, photorealistic, 8k, highly detailed).\n"
    "4. Translate Russian text concepts to beautiful descriptive English scenes."
)


class LLMService:
    def __init__(self) -> None:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel("gemini-1.5-flash")
        self.cache = CacheService()

    async def expand_prompt(self, user_prompt: str) -> str:
        cache_key = self.cache.make_key("prompt", user_prompt.lower().strip())
        cached = await self.cache.get(cache_key)
        if cached:
            logger.info(f"Промпт из кэша: '{user_prompt[:50]}...'")
            return cached

        try:
            response = await self.model.generate_content_async(
                contents=f"{SYSTEM_INSTRUCTION}\n\nUser Idea: {user_prompt}"
            )
            expanded_text = response.text.strip()
            await self.cache.set(cache_key, expanded_text)
            logger.info(f"Промпт расширен Gemini: '{user_prompt}' -> '{expanded_text[:80]}...'")
            return expanded_text

        except Exception as e:
            logger.error(f"Ошибка вызова API Gemini: {e}", exc_info=True)
            return user_prompt
