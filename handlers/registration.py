"""
Сценарий FSM регистрации и пошаговой загрузки селфи.
"""
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from constants import BTN_CANCEL, BTN_START_SELFIE, MIN_SELFIES, MAX_SELFIES
from states.registration_states import RegistrationStates
from services.photo_service import PhotoService
from repositories.user_repository import UserRepository
from keyboards.main_keyboards import get_cancel_keyboard, get_main_menu, get_registration_keyboard

router = Router()
photo_service = PhotoService()
user_repo = UserRepository()


@router.message(F.text == BTN_CANCEL)
async def cancel_handler(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Действие отменено.", reply_markup=get_main_menu())


@router.message(F.text == BTN_START_SELFIE)
async def start_selfie_upload(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    current_photos = await user_repo.get_user_photos_count(user_id)

    if current_photos >= MAX_SELFIES:
        await message.answer(
            f"У вас уже загружен максимум ({MAX_SELFIES}/{MAX_SELFIES}). "
            f"Перейдите к генерации.",
            reply_markup=get_main_menu(),
        )
        return

    await state.set_state(RegistrationStates.waiting_for_selfies)
    await message.answer(
        f"Отправьте селфи как <b>Фотографию</b> (не файлом).\n"
        f"Загружено: {current_photos}/{MAX_SELFIES}",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(RegistrationStates.waiting_for_selfies, F.photo)
async def handle_selfie_photo(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    photo_item = message.photo[-1]

    processing_msg = await message.answer("🔄 Анализирую качество снимка...")

    success, result_msg = await photo_service.validate_and_save_selfie(
        bot=message.bot,
        user_id=user_id,
        file_id=photo_item.file_id,
    )

    await processing_msg.delete()

    if not success:
        await message.answer(
            f"❌ {result_msg}\nПопробуйте загрузить другое фото.",
            reply_markup=get_cancel_keyboard(),
        )
        return

    current_photos = await user_repo.get_user_photos_count(user_id)

    if current_photos >= MIN_SELFIES:
        msg = (
            f"✅ Фото принято! Загружено: {current_photos}/{MAX_SELFIES}.\n"
            f"Биометрия {'полностью готова' if current_photos >= MIN_SELFIES else 'почти готова'}."
        )
        if current_photos < MAX_SELFIES:
            msg += "\nМожете отправить ещё фото для точности или перейти к генерации."
        await message.answer(msg, reply_markup=get_main_menu())
        if current_photos >= MAX_SELFIES:
            await state.clear()
    else:
        await message.answer(
            f"✅ Фото принято. Загружено: {current_photos}/{MAX_SELFIES}.\n"
            f"Нужно ещё {MIN_SELFIES - current_photos} для активации.",
            reply_markup=get_cancel_keyboard(),
        )


@router.message(RegistrationStates.waiting_for_selfies)
async def handle_invalid_selfie_format(message: types.Message) -> None:
    await message.answer(
        "Пожалуйста, отправьте именно <b>фотографию</b> (сжатое изображение), "
        "а не файл или текст.",
        reply_markup=get_cancel_keyboard(),
    )
