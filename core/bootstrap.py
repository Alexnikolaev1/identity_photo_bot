"""
Сборка Bot + Dispatcher и регистрация роутеров.
"""
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage

from config import settings
from handlers import admin, common, gallery, generation, inline, profile, registration
from logger import logger
from middlewares import LoggingMiddleware, ThrottlingMiddleware


def create_bot() -> Bot:
    return Bot(
        token=settings.TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_storage():
    if settings.REDIS_URL:
        try:
            from aiogram.fsm.storage.redis import RedisStorage

            logger.info("FSM: Redis")
            return RedisStorage.from_url(settings.REDIS_URL)
        except Exception as e:
            logger.warning(f"Redis недоступен ({e}) — fallback на MemoryStorage")

    logger.info("FSM: Memory")
    return MemoryStorage()


def create_dispatcher() -> Dispatcher:
    dp = Dispatcher(storage=create_storage())
    dp.update.middleware(LoggingMiddleware())
    dp.message.middleware(ThrottlingMiddleware())

    dp.include_router(registration.router)
    dp.include_router(generation.router)
    dp.include_router(profile.router)
    dp.include_router(gallery.router)
    dp.include_router(inline.router)
    dp.include_router(admin.router)
    dp.include_router(common.router)

    return dp
