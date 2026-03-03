from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database.models import User, UserRole, StudentProfile, Grade, Subject, Attendance, Homework
from keyboards import student
from aiogram.fsm.context import FSMContext
from utils.context import get_current_student_profile

router = Router()

def is_student(message: Message, role: str | None) -> bool:
    # Allow higher roles to access Student handlers if impersonating
    return role in [UserRole.STUDENT.value, UserRole.TEACHER.value, UserRole.SCHOOL_ADMIN.value, UserRole.SUPER_ADMIN.value]

router.message.filter(is_student)
# Filter for callbacks: allow if role is appropriate
router.callback_query.filter(lambda c, role: role in [UserRole.STUDENT.value, UserRole.TEACHER.value, UserRole.SCHOOL_ADMIN.value, UserRole.SUPER_ADMIN.value])

@router.message(F.text == "📊 Baholarim")
async def view_grades(message: Message, session: AsyncSession, user: User, state: FSMContext):
    student_profile = await get_current_student_profile(state, session, user)
    
    if not student_profile:
        # If accessing directly as student, this shouldn't happen usually.
        # If impersonating, maybe setup is wrong.
        await message.answer("❌ Profil xatosi. Administratorga murojaat qiling.", reply_markup=student.get_main_menu())
        return
        
    stmt = select(Grade).options(selectinload(Grade.subject)).where(Grade.student_id == student_profile.id).order_by(Grade.date.desc())
    result = await session.execute(stmt)
    grades = result.scalars().all()
    
    if not grades:
        await message.answer("📭 Sizda hozircha baholar yo'q.", reply_markup=student.get_main_menu())
        return
        
    text = "📊 **Sizning baholaringiz:**\n\n"
    for g in grades:
        text += f"🔹 **{g.subject.name}**: `{g.value}` _({g.date.strftime('%d.%m.%Y')})_\n"
        
    await message.answer(text, parse_mode="Markdown", reply_markup=student.get_main_menu())

@router.message(F.text == "📅 Davomatim")
async def view_attendance(message: Message, session: AsyncSession, user: User, state: FSMContext):
    student_profile = await get_current_student_profile(state, session, user)
    
    if not student_profile:
        await message.answer("❌ Profil xatosi.", reply_markup=student.get_main_menu())
        return

    stmt = select(Attendance).options(selectinload(Attendance.subject)).where(Attendance.student_id == student_profile.id).order_by(Attendance.date.desc()).limit(10)
    result = await session.execute(stmt)
    attendance_records = result.scalars().all()
    
    if not attendance_records:
        await message.answer("📭 Davomat ma'lumotlari yo'q.", reply_markup=student.get_main_menu())
        return

    text = "📅 **So'nggi davomat:**\n\n"
    for att in attendance_records:
        status = "✅ Bor" if att.is_present else "❌ Yo'q"
        text += f"🔹 **{att.subject.name}**: {status} _({att.date.strftime('%d.%m.%Y')})_\n"
    
    await message.answer(text, parse_mode="Markdown", reply_markup=student.get_main_menu())

@router.message(F.text == "📚 Uyga vazifalar")
async def view_homework(message: Message, session: AsyncSession, user: User, state: FSMContext):
    student_profile = await get_current_student_profile(state, session, user)
    
    if not student_profile:
        await message.answer("❌ Profil xatosi.", reply_markup=student.get_main_menu())
        return

    # Get homeworks for student's class
    stmt = select(Homework).options(selectinload(Homework.subject)).where(Homework.class_id == student_profile.class_id).order_by(Homework.created_at.desc()).limit(5)
    result = await session.execute(stmt)
    homeworks = result.scalars().all()
    
    if not homeworks:
        await message.answer("📭 Uyga vazifalar yo'q.", reply_markup=student.get_main_menu())
        return

    text = "📚 **Uyga vazifalar:**\n\n"
    for hw in homeworks:
        text += f"🔹 **{hw.subject.name}**:\n{hw.description}\n_({hw.created_at.strftime('%d.%m.%Y')})_\n\n"
    
    await message.answer(text, parse_mode="Markdown", reply_markup=student.get_main_menu())

@router.message(F.text == "🗓 Dars jadvali")
async def view_schedule(message: Message, session: AsyncSession, user: User):
    # Placeholder for schedule feature
    await message.answer("🗓 Dars jadvali tez orada qo'shiladi.", reply_markup=student.get_main_menu())

@router.message(F.text == "⬅️ Teacher Menu")
async def back_to_teacher(message: Message, state: FSMContext, user: User):
    await state.update_data(impersonated_student_user_id=None)
    
    # Check if we need to go back to School Admin or Teacher
    # If we are impersonating a teacher, we should show teacher menu
    # BUT, we might be a Super Admin impersonating a School Admin impersonating a Teacher...
    # Actually, simpler: whoever was looking at the student, goes back to their previous state.
    # The previous state for "Act as Student" was the Teacher menu (even if viewed by Admin).
    
    from keyboards import teacher
    await message.answer("O'qituvchi menyusiga qaytildi.", reply_markup=teacher.get_main_menu(is_impersonating=True))

