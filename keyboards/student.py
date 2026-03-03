from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def get_main_menu(is_impersonating: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="📊 Baholarim")
    builder.button(text="📅 Davomatim")
    builder.button(text="📚 Uyga vazifalar")
    builder.button(text="🗓 Dars jadvali")
    
    if is_impersonating:
        builder.button(text="⬅️ Teacher Menu")
        
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)
