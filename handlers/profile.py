"""
Обработчики профиля пользователя.
"""
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from config import settings
from constants import BTN_PROFILE, BTN_ADD_PHOTOS, BTN_RESET_PHOTOS, MIN_SELFIES, MAX_SELFIES
from repositories.user_repository import UserRepository
from services.user_service import UserService
from services.usage_service import UsageService
from utils.file_cleanup import cleanup_user_selfies
from keyboards.main_keyboards import (
    get_main_menu,
    get_registration_keyboard,
    get_cancel_keyboard,
    get_profile_keyboard,
)
from states.registration_states import RegistrationStates

router = Router()
user_repo = UserRepository()
user_service = UserService()
usage_service = UsageService()


@router.message(F.text == BTN_PROFILE)
async def show_profile(message: types.Message) -> None:
    user_id = message.from_user.id
    user = await user_repo.get_user(user_id)
    photos_count = await user_repo.get_user_photos_count(user_id)
    is_registered = photos_count >= MIN_SELFIES
    used_today = await usage_service.get_today_count(user_id)
    remaining = max(0, settings.DAILY_GENERATION_LIMIT - used_today)

    status = "✅ Активен" if is_registered else f"⏳ Нужно ещё {max(0, MIN_SELFIES - photos_count)} селфи"
    created = user.get("created_at", "—") if user else "—"

    text = (
        f"👤 <b>Ваш профиль</b>\n\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"📛 Имя: {message.from_user.full_name}\n"
        f"📸 Селфи: {photos_count}/{MAX_SELFIES}\n"
        f"🔐 Статус биометрии: {status}\n"
        f"🎨 Генераций сегодня: {used_today}/{settings.DAILY_GENERATION_LIMIT} "
        f"(осталось {remaining})\n"
        f"📅 Регистрация: {created}"
    )

    if is_registered:
        await message.answer(text, reply_markup=get_profile_keyboard())
    else:
        await message.answer(
            text + f"\n\n⚠️ Загрузите минимум {MIN_SELFIES} селфи для активации генерации.",
            reply_markup=get_registration_keyboard(),
        )


@router.message(F.text == BTN_ADD_PHOTOS)
async def add_more_photos(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    photos_count = await user_repo.get_user_photos_count(user_id)

    if photos_count >= MAX_SELFIES:
        await message.answer(
            f"У вас уже загружен максимум ({MAX_SELFIES}/{MAX_SELFIES}).",
            reply_markup=get_main_menu(),
        )
        return

    await state.set_state(RegistrationStates.waiting_for_selfies)
    await message.answer(
        f"Отправьте селфи как <b>Фотографию</b> (не файлом).\n"
        f"Загружено: {photos_count}/{MAX_SELFIES}",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(F.text == BTN_RESET_PHOTOS)
async def reset_photos(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    photos = await user_repo.get_user_photos(user_id)
    file_paths = [p["file_path"] for p in photos if p.get("file_path")]

    cleanup_user_selfies(user_id, file_paths)
    deleted = await user_repo.delete_user_photos(user_id)
    await state.clear()

    await message.answer(
        f"🗑 Удалено селфи: {deleted} (файлы на диске тоже очищены).\n"
        f"Загрузите новые селфи для повторной настройки биометрии.",
        reply_markup=get_registration_keyboard(),
    )
