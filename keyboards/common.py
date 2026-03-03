from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

def get_main_menu(role_buttons: list[str]) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for button in role_buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="❌ Bekor qilish"))
    return builder.as_markup(resize_keyboard=True)

def get_inline_cancel_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel"))
    return builder.as_markup()

def get_pagination_keyboard(items: list, page: int, callback_prefix: str, items_per_page: int = 5) -> InlineKeyboardMarkup:
    # Basic pagination logic
    start = (page - 1) * items_per_page
    end = start + items_per_page
    
    builder = InlineKeyboardBuilder()
    for item in items[start:end]:
        # Assume item is a dict with 'id' and 'name' or object with attributes
        item_id = getattr(item, 'id', item.get('id'))
        item_name = getattr(item, 'name', item.get('name'))
        builder.add(InlineKeyboardButton(text=item_name, callback_data=f"{callback_prefix}:{item_id}"))
    
    builder.adjust(1)
    
    # Navigation buttons
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton(text="⬅️ Ortga", callback_data=f"{callback_prefix}_page:{page-1}"))
    if end < len(items):
        nav_buttons.append(InlineKeyboardButton(text="Oldinga ➡️", callback_data=f"{callback_prefix}_page:{page+1}"))
        
    if nav_buttons:
        builder.row(*nav_buttons)
        
    return builder.as_markup()
