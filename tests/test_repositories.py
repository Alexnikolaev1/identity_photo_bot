import pytest

from repositories.user_repository import UserRepository
from repositories.gallery_repository import GalleryRepository


@pytest.mark.asyncio
async def test_user_crud(db):
    repo = UserRepository()

    await repo.create_user(1001, "Test User")
    user = await repo.get_user(1001)
    assert user is not None
    assert user["name"] == "Test User"

    await repo.create_user(1001, "Duplicate")
    user = await repo.get_user(1001)
    assert user["name"] == "Test User"


@pytest.mark.asyncio
async def test_user_photos(db):
    repo = UserRepository()
    await repo.create_user(2002, "Photo User")

    await repo.add_user_photo(
        user_id=2002,
        file_id="fid1",
        file_path="/tmp/1.jpg",
        embedding=b"\x00" * 512,
        yaw=1.0,
        pitch=2.0,
        roll=3.0,
    )
    assert await repo.get_user_photos_count(2002) == 1

    photos = await repo.get_user_photos(2002)
    assert len(photos) == 1
    assert photos[0]["yaw"] == 1.0

    deleted = await repo.delete_user_photos(2002)
    assert deleted == 1
    assert await repo.get_user_photos_count(2002) == 0


@pytest.mark.asyncio
async def test_gallery_flow(db):
    user_repo = UserRepository()
    gallery_repo = GalleryRepository()

    await user_repo.create_user(3003, "Gallery User")
    session_id = await gallery_repo.create_session(3003, "киберпанк хакер")
    item_id = await gallery_repo.add_gallery_item(
        3003, session_id, "/tmp/img.jpg", "telegram_file_id_abc"
    )

    assert item_id > 0
    assert await gallery_repo.get_gallery_count(3003) == 1

    items = await gallery_repo.get_user_gallery(3003)
    assert items[0]["prompt"] == "киберпанк хакер"
    assert items[0]["image_file_id"] == "telegram_file_id_abc"

    found = await gallery_repo.search_gallery(3003, "кибер")
    assert len(found) == 1

    item = await gallery_repo.get_gallery_item(item_id, 3003)
    assert item is not None
