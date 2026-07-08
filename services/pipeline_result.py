"""
Результат пайплайна генерации и коды ошибок.
"""
from dataclasses import dataclass
from enum import Enum


class PipelineError(str, Enum):
    LLM_FAILED = "llm_failed"
    IMAGE_FAILED = "image_failed"
    LIMIT_EXCEEDED = "limit_exceeded"
    UNKNOWN = "unknown"


USER_ERROR_MESSAGES = {
    PipelineError.LLM_FAILED: (
        "❌ Не удалось обработать запрос через Gemini.\n"
        "Проверьте GEMINI_API_KEY или повторите позже."
    ),
    PipelineError.IMAGE_FAILED: (
        "❌ Сервисы генерации изображений временно недоступны.\n"
        "Бот попробовал несколько провайдеров — повторите через 1–2 минуты."
    ),
    PipelineError.LIMIT_EXCEEDED: (
        "⏳ Достигнут дневной лимит генераций.\n"
        "Лимит обновится завтра."
    ),
    PipelineError.UNKNOWN: (
        "❌ Произошла непредвиденная ошибка.\n"
        "Попробуйте позже или обратитесь к администратору."
    ),
}


@dataclass
class PipelineResult:
    success: bool
    image_bytes: bytes = b""
    final_prompt: str = ""
    face_swapped: bool = False
    error: PipelineError = PipelineError.UNKNOWN
    error_detail: str = ""

    @property
    def user_message(self) -> str:
        if self.success:
            return ""
        base = USER_ERROR_MESSAGES.get(self.error, USER_ERROR_MESSAGES[PipelineError.UNKNOWN])
        if self.error_detail and self.error != PipelineError.LIMIT_EXCEEDED:
            return f"{base}\n\n<i>{self.error_detail[:200]}</i>"
        return base
