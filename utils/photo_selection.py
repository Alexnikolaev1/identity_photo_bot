"""Утилиты выбора исходного селфи без тяжёлых ML-зависимостей."""
from typing import List, Optional


def pick_best_source_photo(photos: List[dict]) -> Optional[str]:
    """Выбирает наиболее фронтальное селфи для подмены лица."""
    if not photos:
        return None
    best = min(photos, key=lambda p: abs(p.get("yaw", 0)) + abs(p.get("pitch", 0)))
    return best.get("file_path")
