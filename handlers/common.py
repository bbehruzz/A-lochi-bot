from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import User, UserRole
from config import settings
from keyboards import super_admin, school_admin, teacher, student

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession, user: User | None):
    if not user:
        if message.from_user.id == settings.SUPER_ADMIN_ID:
            # Create super admin
            new_user = User(
                id=message.from_user.id,
                full_name=message.from_user.full_name,
                username=message.from_user.username,
                role=UserRole.SUPER_ADMIN.value
            )
            session.add(new_user)
            await session.commit()
            await message.answer(
                "👋 Assalomu alaykum, Super Admin! Tizim ishga tushirildi.",
                reply_markup=super_admin.get_main_menu()
            )
        else:
            await message.answer(
                "⛔ Siz tizimda ro'yxatdan o'tmagansiz.\n\n"
                "Iltimos, maktab administratoriga murojaat qiling.\n"
                f"Sizning ID: `{message.from_user.id}` (bu xabarni administratorga yuboring)",
                parse_mode="Markdown"
            )
    else:
        role = user.role
        if role == UserRole.SUPER_ADMIN.value:
            await message.answer(
                f"👋 Qaytganingiz bilan, {user.full_name}!\nSizning rolingiz: Super Admin 👑",
                reply_markup=super_admin.get_main_menu()
            )
        elif role == UserRole.SCHOOL_ADMIN.value:
            await message.answer(
                f"👋 Qaytganingiz bilan, {user.full_name}!\nSizning rolingiz: Maktab Administratori 🏫",
                reply_markup=school_admin.get_main_menu()
            )
        elif role == UserRole.TEACHER.value:
            await message.answer(
                f"👋 Qaytganingiz bilan, {user.full_name}!\nSizning rolingiz: O'qituvchi 👨‍🏫",
                reply_markup=teacher.get_main_menu()
            )
        elif role == UserRole.STUDENT.value:
            await message.answer(
                f"👋 Qaytganingiz bilan, {user.full_name}!\nSizning rolingiz: O'quvchi 👨‍🎓",
                reply_markup=student.get_main_menu()
            )
        else:
            await message.answer(f"👋 Qaytganingiz bilan, {user.full_name}! Rol: {role}")
