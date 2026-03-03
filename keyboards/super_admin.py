from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

def get_main_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="🏫 Maktab yaratish")
    builder.button(text="📋 Maktablar ro'yxati")
    builder.button(text="➕ Maktab adminini qo'shish")
    builder.button(text="👑 Super Admin qo'shish")
    builder.button(text="🏫 Maktabni boshqarish")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def get_schools_list_keyboard(schools: list, callback_prefix: str = "school") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for school in schools:
        builder.button(text=f"{school.name} (ID: {school.id})", callback_data=f"{callback_prefix}_{school.id}")
    builder.adjust(1)
    return builder.as_markup()
