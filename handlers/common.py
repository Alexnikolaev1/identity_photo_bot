from aiogram import Router, types
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from constants import BTN_HELP
from services.user_service import UserService
from keyboards.main_keyboards import get_main_menu, get_registration_keyboard
from repositories.user_repository import UserRepository

router = Router()
user_service = UserService()
user_repo = UserRepository()

HELP_TEXT = (
    "🤖 <b>Гид по системе IDENTITY AI:</b>\n\n"
    "1. <b>Загрузка селфи</b> — требуется 3–5 чётких фото без фильтров, "
    "сильных наклонов головы и очков.\n"
    "2. <b>Генерация образов</b> — пишите идеи на русском или английском. "
    "Gemini оптимизирует запрос до кинематографического уровня.\n"
    "3. <b>Face Swap</b> — ваше лицо автоматически интегрируется в сгенерированный образ.\n"
    "4. <b>Галерея</b> — все образы сохраняются и доступны в меню.\n"
    "5. <b>Inline-режим</b> — введите @имя_бота в любом чате для поиска и шаринга образов.\n"
    "6. <b>Очередь</b> — задачи выполняются последовательно для стабильной работы.\n\n"
    "⚡ <i>Ядро: InsightFace / Flux / Gemini 1.5 Flash</i>"
)


@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    user_id = message.from_user.id

    await user_repo.create_user(user_id, message.from_user.full_name)

    if await user_service.is_user_registered(user_id):
        await message.answer(
            f"👋 С возвращением, <b>{message.from_user.first_name}</b>!\n\n"
            f"Твой цифровой слепок активен и готов к интеграции в нейросети. "
            f"Выбери действие в меню ниже.",
            reply_markup=get_main_menu(),
        )
    else:
        await message.answer(
            f"Приветствую, <b>{message.from_user.first_name}</b>! "
            f"Добро пожаловать в <b>IDENTITY AI</b>.\n\n"
            f"Для генерации фотореалистичных изображений со своим участием "
            f"системе нужно построить вашу биометрическую модель.\n\n"
            f"📸 Загрузите от 3 до 5 качественных селфи.",
            reply_markup=get_registration_keyboard(),
        )


@router.message(Command("help"))
@router.message(lambda m: m.text == BTN_HELP)
async def cmd_help(message: types.Message) -> None:
    await message.answer(HELP_TEXT, reply_markup=get_main_menu())
