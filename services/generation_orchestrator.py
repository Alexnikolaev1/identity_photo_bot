"""
Оркестратор пайплайна генерации IDENTITY AI.
"""
from typing import Awaitable, Callable, Optional

from config import settings
from logger import logger
from repositories.user_repository import UserRepository
from services.face_swap_service import FaceSwapService
from services.image_generator_chain import ImageGeneratorChain
from services.llm_service import LLMService
from services.pipeline_result import PipelineError, PipelineResult
from utils.photo_selection import pick_best_source_photo

ProgressCallback = Callable[[str, str], Awaitable[None]]


class GenerationOrchestrator:
    STAGE_LLM = ("llm", "🧠 <b>Gemini</b> оптимизирует ваш запрос...")
    STAGE_IMAGE = ("image", "🎨 <b>Flux</b> генерирует изображение...")
    STAGE_FACESWAP = ("faceswap", "🎭 <b>Face Swap</b> — интеграция вашего лица...")
    STAGE_DONE = ("done", "✨ <b>Финализация</b> образа...")

    def __init__(self) -> None:
        self.llm_service = LLMService()
        self.image_generator = ImageGeneratorChain()
        self.face_swap_service = FaceSwapService()
        self.user_repo = UserRepository()

    async def _notify(
        self, callback: Optional[ProgressCallback], stage: tuple[str, str], detail: str = ""
    ) -> None:
        if callback:
            text = stage[1] + (f"\n<i>{detail}</i>" if detail else "")
            await callback(stage[0], text)

    async def run_pipeline(
        self,
        user_id: int,
        prompt_idea: str,
        on_progress: Optional[ProgressCallback] = None,
    ) -> PipelineResult:
        try:
            logger.info(f"Оркестрация генерации для user_id={user_id}")

            await self._notify(on_progress, self.STAGE_LLM)
            try:
                refined_prompt = await self.llm_service.expand_prompt(prompt_idea)
            except Exception as e:
                logger.error(f"LLM ошибка: {e}", exc_info=True)
                return PipelineResult(
                    success=False,
                    error=PipelineError.LLM_FAILED,
                    error_detail=str(e),
                )

            await self._notify(on_progress, self.STAGE_IMAGE, "Пробую несколько провайдеров...")
            try:
                image_bytes = await self.image_generator.generate(
                    prompt=refined_prompt,
                    width=settings.IMAGE_SIZE,
                    height=settings.IMAGE_SIZE,
                )
            except Exception as e:
                logger.error(f"Image generation ошибка: {e}", exc_info=True)
                return PipelineResult(
                    success=False,
                    error=PipelineError.IMAGE_FAILED,
                    error_detail=str(e),
                )

            face_swapped = False
            photos = await self.user_repo.get_user_photos(user_id)
            source_path = pick_best_source_photo(photos)

            if source_path and self.face_swap_service.is_available:
                await self._notify(on_progress, self.STAGE_FACESWAP)
                success, swapped_bytes, swap_msg = await self.face_swap_service.swap_face(
                    source_path, image_bytes
                )
                if success:
                    image_bytes = swapped_bytes
                    face_swapped = True
                    logger.info(f"Face swap OK для {user_id}: {swap_msg}")
                else:
                    logger.warning(f"Face swap пропущен для {user_id}: {swap_msg}")
            elif not self.face_swap_service.is_available:
                logger.warning("Модель face swap недоступна — пропуск подмены лица")

            await self._notify(on_progress, self.STAGE_DONE)
            return PipelineResult(
                success=True,
                image_bytes=image_bytes,
                final_prompt=refined_prompt,
                face_swapped=face_swapped,
            )

        except Exception as e:
            logger.error(f"Критическая ошибка оркестратора для {user_id}: {e}", exc_info=True)
            return PipelineResult(
                success=False,
                error=PipelineError.UNKNOWN,
                error_detail=str(e),
            )
