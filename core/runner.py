"""
Запуск бота: long polling или webhook + health endpoint.
"""
import asyncio

from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from config import settings
from core.bootstrap import create_bot, create_dispatcher
from db.client import DbClient
from logger import logger
from queue_manager.task_queue import task_queue


async def health_handler(_request: web.Request) -> web.Response:
    from pathlib import Path
    from services.face_swap_service import FaceSwapService

    data_root = Path(settings.DATA_ROOT)
    return web.json_response(
        {
            "status": "ok",
            "service": "identity-ai",
            "mode": settings.BOT_MODE,
            "database": DbClient.dialect,
            "face_swap": FaceSwapService().is_available,
            "data_root_exists": data_root.exists(),
            "queue_active": task_queue.active_count,
        }
    )


async def run_polling() -> None:
    bot = create_bot()
    dp = create_dispatcher()

    logger.info("Запуск Long Polling...")
    await bot.delete_webhook(drop_pending_updates=True)

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


async def run_webhook() -> None:
    bot = create_bot()
    dp = create_dispatcher()

    app = web.Application()
    app.router.add_get("/health", health_handler)
    app.router.add_get("/", health_handler)

    webhook_requests = SimpleRequestHandler(dispatcher=dp, bot=bot)
    webhook_requests.register(app, path=settings.WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)

    await bot.set_webhook(
        settings.full_webhook_url,
        drop_pending_updates=True,
    )

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(
        runner,
        host=settings.WEBAPP_HOST,
        port=settings.effective_webapp_port,
    )
    await site.start()

    logger.info(
        f"Webhook запущен: {settings.full_webhook_url} "
        f"(порт {settings.effective_webapp_port})"
    )

    try:
        await asyncio.Event().wait()
    finally:
        await bot.delete_webhook()
        await bot.session.close()
        await runner.cleanup()


async def run() -> None:
    if settings.is_webhook_mode:
        await run_webhook()
    else:
        await run_polling()
