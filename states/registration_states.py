"""
Состояния FSM для процесса регистрации и загрузки селфи.
"""
from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    waiting_for_selfies = State()
