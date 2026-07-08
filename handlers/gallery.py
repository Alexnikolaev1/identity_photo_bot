"""
Обработчики галереи сгенерированных образов.
"""
from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from constants import BTN_GALLERY, GALLERY_PAGE_SIZE
from services.gallery_service import GalleryService
from keyboards.main_keyboards import get_main_menu

router = Router()
gallery_service = GalleryService()


def _gallery_keyboard(page: int, total: int) -> InlineKeyboardMarkup:
    total_pages = max(1, (total + GALLERY_PAGE_SIZE - 1) // GALLERY_PAGE_SIZE)
    buttons = []
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton(text="◀️ Назад", callback_data=f"gallery:{page - 1}"))
    nav_row.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="gallery:noop"))
    if (page + 1) * GALLERY_PAGE_SIZE < total:
        nav_row.append(InlineKeyboardButton(text="Вперёд ▶️", callback_data=f"gallery:{page + 1}"))
    if nav_row:
        buttons.append(nav_row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.message(F.text == BTN_GALLERY)
async def show_gallery(message: types.Message) -> None:
    user_id = message.from_user.id
    items, total = await gallery_service.get_gallery_page(user_id, page=0)

    if total == 0:
        await message.answer(
            "📚 Ваша галерея пока пуста.\n"
            "Сгенерируйте первый образ через меню «🎨 Сгенерировать образ».",
            reply_markup=get_main_menu(),
        )
        return

    await message.answer(
        f"📚 <b>Ваша галерея</b> — {total} образ(ов)\n"
        f"Показаны последние генерации:",
        reply_markup=get_main_menu(),
    )

    for item in items:
        prompt_preview = item["prompt"][:80] + ("…" if len(item["prompt"]) > 80 else "")
        await message.answer_photo(
            photo=gallery_service.resolve_photo(item),
            caption=f"💡 <i>{prompt_preview}</i>\n📅 {item['created_at']}",
        )

    if total > GALLERY_PAGE_SIZE:
        await message.answer(
            "Листайте галерею с помощью кнопок:",
            reply_markup=_gallery_keyboard(0, total),
        )


@router.callback_query(F.data.startswith("gallery:"))
async def gallery_pagination(callback: types.CallbackQuery) -> None:
    action = callback.data.split(":")[1]
    if action == "noop":
        await callback.answer()
        return

    page = int(action)
    user_id = callback.from_user.id
    items, total = await gallery_service.get_gallery_page(user_id, page=page)

    await callback.message.edit_text(
        f"📚 <b>Страница {page + 1}</b> — образы {page * GALLERY_PAGE_SIZE + 1}–{min((page + 1) * GALLERY_PAGE_SIZE, total)} из {total}",
        reply_markup=_gallery_keyboard(page, total),
    )

    for item in items:
        prompt_preview = item["prompt"][:80] + ("…" if len(item["prompt"]) > 80 else "")
        await callback.message.answer_photo(
            photo=gallery_service.resolve_photo(item),
            caption=f"💡 <i>{prompt_preview}</i>\n📅 {item['created_at']}",
        )

    await callback.answer()
