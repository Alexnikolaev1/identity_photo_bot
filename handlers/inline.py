"""
Inline-режим: быстрый поиск и шаринг образов из галереи.
"""
from aiogram import Router
from aiogram.types import (
    InlineQuery,
    InlineQueryResultArticle,
    InlineQueryResultCachedPhoto,
    InputTextMessageContent,
)

from repositories.gallery_repository import GalleryRepository
from services.user_service import UserService

router = Router()
gallery_repo = GalleryRepository()
user_service = UserService()


@router.inline_query()
async def inline_gallery_search(inline_query: InlineQuery) -> None:
    user_id = inline_query.from_user.id
    query = (inline_query.query or "").strip()

    if not await user_service.is_user_registered(user_id):
        await inline_query.answer(
            results=[
                InlineQueryResultArticle(
                    id="not_registered",
                    title="Сначала загрузите селфи",
                    description="Нужно 3–5 селфи для активации IDENTITY AI",
                    input_message_content=InputTextMessageContent(
                        message_text="📸 Загрузите селфи в @боте, чтобы начать генерировать образы!"
                    ),
                )
            ],
            cache_time=10,
            is_personal=True,
        )
        return

    if query:
        items = await gallery_repo.search_gallery(user_id, query, limit=20)
    else:
        items = await gallery_repo.get_user_gallery(user_id, limit=20)

    if not items:
        await inline_query.answer(
            results=[
                InlineQueryResultArticle(
                    id="empty",
                    title="Галерея пуста",
                    description="Сгенерируйте первый образ через меню бота",
                    input_message_content=InputTextMessageContent(
                        message_text="🎨 Сгенерируйте образ в @боте — и он появится здесь!"
                    ),
                )
            ],
            cache_time=10,
            is_personal=True,
        )
        return

    results = []
    for item in items:
        prompt = item["prompt"]
        title = prompt[:64] + ("…" if len(prompt) > 64 else "")
        file_id = item.get("image_file_id")

        if file_id:
            results.append(
                InlineQueryResultCachedPhoto(
                    id=str(item["id"]),
                    photo_file_id=file_id,
                    title=title,
                    description=prompt[:120],
                    caption=f"✨ <b>IDENTITY AI</b>\n💡 <i>{prompt[:200]}</i>",
                )
            )
        else:
            results.append(
                InlineQueryResultArticle(
                    id=str(item["id"]),
                    title=title,
                    description=prompt[:120],
                    input_message_content=InputTextMessageContent(
                        message_text=f"✨ <b>Мой образ IDENTITY AI</b>\n\n💡 <i>{prompt}</i>"
                    ),
                )
            )

    await inline_query.answer(
        results=results[:50],
        cache_time=30,
        is_personal=True,
    )
