"""
Состояния FSM для процесса генерации изображений.
"""
from aiogram.fsm.state import State, StatesGroup

class GenerationStates(StatesGroup):
    waiting_for_prompt = State()  # Ожидание идеи или промпта от пользователя