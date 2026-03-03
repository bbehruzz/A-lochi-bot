from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

def get_main_menu(is_super_admin: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="➕ Sinf yaratish")
    builder.button(text="➕ Fan yaratish")
    builder.button(text="👨‍🏫 O'qituvchi qo'shish")
    builder.button(text="👨‍🎓 O'quvchi qo'shish")
    builder.button(text="📋 Sinflar ro'yxati")
    builder.button(text="📌 O'qituvchini biriktirish")
    builder.button(text="📢 E'lon berish")
    builder.button(text="ℹ️ O'qituvchi ma'lumotlari")
    builder.button(text="👨‍🏫 O'qituvchi sifatida kirish")
    
    if is_super_admin:
        builder.button(text="⬅️ Super Admin Menu")
        
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def get_classes_keyboard(classes: list, callback_prefix: str = "class") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cls in classes:
        builder.button(text=f"{cls.name} (ID: {cls.id})", callback_data=f"{callback_prefix}_{cls.id}")
    builder.adjust(1)
    return builder.as_markup()

def get_subjects_keyboard(subjects: list, callback_prefix: str = "subject") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for subject in subjects:
        builder.button(text=f"{subject.name}", callback_data=f"{callback_prefix}_{subject.id}")
    builder.adjust(1)
    return builder.as_markup()

def get_teachers_keyboard(teachers: list, callback_prefix: str = "teacher") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for teacher in teachers:
        builder.button(text=f"{teacher.full_name}", callback_data=f"{callback_prefix}_{teacher.id}")
    builder.adjust(1)
    return builder.as_markup()
