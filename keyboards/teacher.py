from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

def get_main_menu(is_impersonating: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="📚 Sinflarim")
    builder.button(text="📝 Baholash")
    builder.button(text="✅ Davomat qilish")
    builder.button(text="📖 Uyga vazifa berish")
    builder.button(text="📊 Jurnalni yuklash")
    builder.button(text="ℹ️ O'quvchi ma'lumotlari")
    builder.button(text="👨‍🎓 O'quvchi sifatida kirish")
    
    if is_impersonating:
        builder.button(text="⬅️ School Admin Menu")
        
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def get_grades_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for grade in range(1, 6):
        builder.button(text=str(grade), callback_data=f"grade_{grade}")
    builder.adjust(5)
    return builder.as_markup()

def get_students_keyboard(students: list, callback_prefix: str = "student") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for student in students:
        # Use user.full_name if available via relation, or fallback
        name = getattr(student, 'full_name', 'Student')
        if hasattr(student, 'user'):
            name = student.user.full_name
            
        builder.button(text=name, callback_data=f"{callback_prefix}_{student.id}") # passing student_profile.id usually
    builder.adjust(1)
    return builder.as_markup()

def get_attendance_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Bor", callback_data="att_present")
    builder.button(text="❌ Yo'q", callback_data="att_absent")
    builder.adjust(2)
    return builder.as_markup()
