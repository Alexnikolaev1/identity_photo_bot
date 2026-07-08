"""
Админ-команды: статистика и мониторинг.
"""
from aiogram import Router, types
from aiogram.filters import Command

from config import settings
from db.client import DbClient
from queue_manager.task_queue import task_queue
from services.usage_service import UsageService
from services.face_swap_service import FaceSwapService

router = Router()
usage_service = UsageService()


@router.message(Command("stats"))
async def cmd_stats(message: types.Message) -> None:
    if not settings.is_admin(message.from_user.id):
        await message.answer("⛔ Команда доступна только администратору.")
        return

    stats = await usage_service.get_stats()
    face_swap = FaceSwapService()

    text = (
        f"📊 <b>IDENTITY AI — статистика</b>\n\n"
        f"👥 Пользователей: {stats['users']}\n"
        f"📸 Селфи в базе: {stats['photos']}\n"
        f"🎨 Всего генераций: {stats['sessions']}\n"
        f"📚 В галерее: {stats['gallery']}\n"
        f"📅 Сегодня: {stats['today_generations']}\n\n"
        f"⚙️ БД: <code>{DbClient.dialect}</code>\n"
        f"🔄 Активных задач: {task_queue.active_count}\n"
        f"✅ Обработано задач: {task_queue.total_processed}\n"
        f"🎭 Face Swap: {'✅' if face_swap.is_available else '❌'}\n"
        f"🌐 Режим: <code>{settings.BOT_MODE}</code>\n"
        f"💾 DATA_ROOT: <code>{settings.DATA_ROOT}</code>"
    )
    await message.answer(text)


@router.message(Command("ping"))
async def cmd_ping(message: types.Message) -> None:
    if not settings.is_admin(message.from_user.id):
        return
    await message.answer("🏓 Pong — бот работает.")
