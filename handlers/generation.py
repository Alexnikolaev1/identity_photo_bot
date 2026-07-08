"""
Обработчики команд и состояний интерактивной генерации образов.
"""
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile

from constants import BTN_GENERATE, BTN_CANCEL
from states.generation_states import GenerationStates
from services.user_service import UserService
from services.generation_orchestrator import GenerationOrchestrator
from services.gallery_service import GalleryService
from services.usage_service import UsageService
from services.pipeline_result import PipelineError
from queue_manager.task_queue import task_queue
from keyboards.main_keyboards import get_cancel_keyboard, get_main_menu
from logger import logger

router = Router()
user_service = UserService()
orchestrator = GenerationOrchestrator()
gallery_service = GalleryService()
usage_service = UsageService()


@router.message(F.text == BTN_GENERATE)
async def start_generation_process(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id

    if not await user_service.is_user_registered(user_id):
        await message.answer(
            "⚠️ Для генерации образов необходимо сначала завершить настройку профиля "
            "и загрузить от 3 до 5 селфи-снимков.",
            reply_markup=get_main_menu(),
        )
        return

    can_gen, limit_msg, remaining = await usage_service.can_generate(user_id)
    if not can_gen:
        await message.answer(
            f"⏳ {limit_msg}\nЛимит обновится завтра (UTC).",
            reply_markup=get_main_menu(),
        )
        return

    await state.set_state(GenerationStates.waiting_for_prompt)
    await message.answer(
        f"Напишите идею для образа на русском или английском.\n"
        f"Осталось генераций сегодня: <b>{remaining}</b>\n\n"
        f"<b>Примеры:</b>\n"
        f"• <i>Викинг на фоне заснеженных гор</i>\n"
        f"• <i>Киберпанк-хакер в неоновых очках</i>",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(GenerationStates.waiting_for_prompt, F.text)
async def handle_generation_prompt(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_idea = message.text.strip()

    if user_idea == BTN_CANCEL:
        await state.clear()
        await message.answer("Возврат в главное меню.", reply_markup=get_main_menu())
        return

    if len(user_idea) < 3:
        await message.answer("Опишите идею подробнее (минимум 3 символа).")
        return

    if len(user_idea) > 500:
        await message.answer("Слишком длинный запрос. Сократите до 500 символов.")
        return

    can_gen, limit_msg, _ = await usage_service.can_generate(user_id)
    if not can_gen:
        await state.clear()
        await message.answer(f"⏳ {limit_msg}", reply_markup=get_main_menu())
        return

    await state.clear()

    queue_note = ""
    if task_queue.active_count >= 1:
        queue_note = "\n⏳ В очереди — дождитесь завершения текущей генерации."

    status_msg = await message.answer(
        f"🧠 <b>Gemini</b> оптимизирует ваш запрос...{queue_note}",
    )

    async def on_progress(_stage: str, text: str) -> None:
        try:
            await status_msg.edit_text(text + queue_note)
        except Exception:
            pass

    async def _run_pipeline():
        return await orchestrator.run_pipeline(user_id, user_idea, on_progress=on_progress)

    result = await task_queue.enqueue(
        _run_pipeline,
        task_name=f"generation_{user_id}",
    )

    try:
        await status_msg.delete()
    except Exception:
        pass

    if not result.success:
        if result.error == PipelineError.LIMIT_EXCEEDED:
            msg = result.user_message
        else:
            msg = result.user_message
        await message.answer(msg, reply_markup=get_main_menu())
        return

    swap_note = "🎭 Ваше лицо интегрировано в образ." if result.face_swapped else ""
    input_file = BufferedInputFile(result.image_bytes, filename=f"generation_{user_id}.jpg")

    sent = await message.answer_photo(
        photo=input_file,
        caption=(
            f"✨ <b>Ваш образ готов!</b>\n"
            f"{swap_note}\n\n"
            f"🔍 <i>ИИ-промпт:</i> <code>{result.final_prompt[:200]}</code>"
        ),
        reply_markup=get_main_menu(),
    )

    try:
        file_id = sent.photo[-1].file_id
        await gallery_service.save_generation(
            user_id=user_id,
            user_idea=user_idea,
            image_bytes=result.image_bytes,
            image_file_id=file_id,
        )
    except Exception as e:
        logger.warning(f"Не удалось сохранить в галерею для {user_id}: {e}")
