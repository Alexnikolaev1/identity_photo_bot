"""
Удаление локальных файлов пользователя (селфи, галерея).
"""
import shutil
from pathlib import Path
from typing import Iterable

from config import settings
from logger import logger


def _safe_unlink(path: Path) -> bool:
    try:
        if path.is_file():
            path.unlink()
            return True
    except OSError as e:
        logger.warning(f"Не удалось удалить {path}: {e}")
    return False


def cleanup_paths(paths: Iterable[str]) -> int:
    removed = 0
    for raw in paths:
        if raw and _safe_unlink(Path(raw)):
            removed += 1
    return removed


def cleanup_user_selfies(user_id: int, file_paths: Iterable[str]) -> int:
    removed = cleanup_paths(file_paths)
    selfie_dir = Path(settings.TEMP_PATH) / f"user_{user_id}"
    if selfie_dir.exists():
        shutil.rmtree(selfie_dir, ignore_errors=True)
        logger.info(f"Очищена директория селфи: {selfie_dir}")
    return removed
