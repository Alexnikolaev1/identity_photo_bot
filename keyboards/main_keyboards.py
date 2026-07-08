"""
Компоновка клавиатур интерфейса.
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from constants import (
    BTN_PROFILE, BTN_GENERATE, BTN_GALLERY, BTN_HELP,
    BTN_CANCEL, BTN_START_SELFIE, BTN_ADD_PHOTOS, BTN_RESET_PHOTOS,
)


def get_main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_PROFILE), KeyboardButton(text=BTN_GENERATE)],
            [KeyboardButton(text=BTN_GALLERY), KeyboardButton(text=BTN_HELP)],
        ],
        resize_keyboard=True,
    )


def get_registration_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=BTN_START_SELFIE)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=BTN_CANCEL)]],
        resize_keyboard=True,
    )


def get_profile_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_ADD_PHOTOS), KeyboardButton(text=BTN_RESET_PHOTOS)],
            [KeyboardButton(text=BTN_GENERATE), KeyboardButton(text=BTN_GALLERY)],
        ],
        resize_keyboard=True,
    )
