import pytest

from repositories.gallery_repository import GalleryRepository
from services.usage_service import UsageService


@pytest.mark.asyncio
async def test_daily_limit(db):
    usage = UsageService()
    gallery = GalleryRepository()

    user_id = 9001
    limit = 3

    from config import settings
    original = settings.DAILY_GENERATION_LIMIT
    object.__setattr__(settings, "DAILY_GENERATION_LIMIT", limit)

    try:
        for i in range(limit):
            sid = await gallery.create_session(user_id, f"prompt {i}")
            await gallery.add_gallery_item(user_id, sid, f"/tmp/{i}.jpg")

        can, msg, remaining = await usage.can_generate(user_id)
        assert not can
        assert remaining == 0
        assert str(limit) in msg

        count = await usage.get_today_count(user_id)
        assert count == limit
    finally:
        object.__setattr__(settings, "DAILY_GENERATION_LIMIT", original)


@pytest.mark.asyncio
async def test_usage_stats(db):
    usage = UsageService()
    stats = await usage.get_stats()
    assert "users" in stats
    assert "today_generations" in stats
