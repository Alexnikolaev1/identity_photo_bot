import pytest

from services.cache_service import CacheService
from utils.photo_selection import pick_best_source_photo


@pytest.mark.asyncio
async def test_cache_set_get(db):
    cache = CacheService()
    key = cache.make_key("test", "hello world")

    await cache.set(key, "expanded prompt")
    value = await cache.get(key)
    assert value == "expanded prompt"


@pytest.mark.asyncio
async def test_cache_miss(db):
    cache = CacheService()
    assert await cache.get("nonexistent:key") is None


def test_pick_best_source_photo():
    photos = [
        {"file_path": "/a.jpg", "yaw": 30.0, "pitch": 10.0},
        {"file_path": "/b.jpg", "yaw": 2.0, "pitch": 3.0},
        {"file_path": "/c.jpg", "yaw": 15.0, "pitch": 5.0},
    ]
    best = pick_best_source_photo(photos)
    assert best == "/b.jpg"


def test_pick_best_source_photo_empty():
    assert pick_best_source_photo([]) is None
