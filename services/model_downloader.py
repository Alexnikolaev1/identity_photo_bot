"""
Автоматическая загрузка нейросетевых моделей при старте.
"""
from pathlib import Path

import aiohttp

from config import settings
from logger import logger


async def ensure_face_swap_model() -> bool:
    """Скачивает inswapper_128.onnx, если модель отсутствует."""
    model_path = Path(settings.MODELS_PATH) / settings.FACE_SWAP_MODEL

    if model_path.exists() and model_path.stat().st_size > 1_000_000:
        logger.info(f"Модель face swap найдена: {model_path}")
        return True

    if not settings.AUTO_DOWNLOAD_MODELS:
        logger.warning(
            f"Модель {model_path} не найдена. AUTO_DOWNLOAD_MODELS=false — face swap отключён."
        )
        return False

    logger.info(f"Скачивание модели face swap из {settings.INSWAPPER_MODEL_URL}...")
    model_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = model_path.with_suffix(".onnx.tmp")

    try:
        timeout = aiohttp.ClientTimeout(total=300)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(settings.INSWAPPER_MODEL_URL) as response:
                if response.status != 200:
                    logger.error(f"Не удалось скачать модель: HTTP {response.status}")
                    return False
                tmp_path.write_bytes(await response.read())

        tmp_path.rename(model_path)
        logger.info(f"Модель face swap сохранена: {model_path} ({model_path.stat().st_size // 1024} KB)")
        return True

    except Exception as e:
        logger.error(f"Ошибка загрузки модели face swap: {e}", exc_info=True)
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        return False


async def ensure_all_models() -> None:
    await ensure_face_swap_model()
