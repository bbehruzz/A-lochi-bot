from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, FSInputFile
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from database.models import User, UserRole, School, Class, TeacherProfile, StudentProfile, Subject, TeachingAssignment, Grade, Attendance, Homework
from keyboards import teacher, common, school_admin
from openpyxl import Workbook
import os
from datetime import datetime

router = Router()

from utils.context import get_current_teacher_profile

def is_teacher(message: Message, role: str | None) -> bool:
    # Allow higher roles
    return role in [UserRole.TEACHER.value, UserRole.SCHOOL_ADMIN.value, UserRole.SUPER_ADMIN.value]

router.message.filter(is_teacher)
router.callback_query.filter(lambda c, role: role in [UserRole.TEACHER.value, UserRole.SCHOOL_ADMIN.value, UserRole.SUPER_ADMIN.value])

class GradeStates(StatesGroup):
    waiting_for_class_id = State()
    waiting_for_subject_id = State()
    waiting_for_student_id = State()
    waiting_for_grade = State()

class AttendanceStates(StatesGroup):
    waiting_for_class_id = State()
    waiting_for_subject_id = State()
    waiting_for_student_id = State()

class HomeworkStates(StatesGroup):
    waiting_for_class_id = State()
    waiting_for_subject_id = State()
    waiting_for_description = State()

class StudentInfoStates(StatesGroup):
    waiting_for_class_id = State()

class ExportStates(StatesGroup):
    waiting_for_class_id = State()
    waiting_for_subject_id = State()

class ImpersonateStudentStates(StatesGroup):
    waiting_for_class_id = State()

# --- Main Menu Handlers ---

@router.message(F.text == "👨‍🎓 O'quvchi sifatida kirish")
async def start_impersonate_student(message: Message, state: FSMContext, session: AsyncSession, user: User):
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    if not teacher_profile:
        await message.answer("❌ Profil xatosi.", reply_markup=teacher.get_main_menu())
        return

    stmt = select(Class).join(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher_profile.id).distinct()
    result = await session.execute(stmt)
    classes = result.scalars().all()
    
    if not classes:
        await message.answer("📭 Sizga sinflar biriktirilmagan.", reply_markup=teacher.get_main_menu())
        return

    await message.answer("Kirish uchun sinfni tanlang:", reply_markup=school_admin.get_classes_keyboard(classes, callback_prefix="god_stud_cls"))
    await state.set_state(ImpersonateStudentStates.waiting_for_class_id)

@router.message(F.text == "📚 Sinflarim")
async def my_classes(message: Message, session: AsyncSession, user: User, state: FSMContext):
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    if not teacher_profile:
        await message.answer("❌ Profil xatosi. Administratorga murojaat qiling.", reply_markup=teacher.get_main_menu())
        return

    stmt = select(Class, Subject).join(TeachingAssignment, TeachingAssignment.class_id == Class.id).join(Subject, TeachingAssignment.subject_id == Subject.id).where(
        TeachingAssignment.teacher_id == teacher_profile.id
    )
    result = await session.execute(stmt)
    assignments = result.all()
    
    if not assignments:
        await message.answer("📭 Sizga sinflar biriktirilmagan.", reply_markup=teacher.get_main_menu())
        return

    text = "📚 **Mening sinflarim:**\n\n"
    for cls, subj in assignments:
        text += f"🔹 Sinf: **{cls.name}** | Fan: **{subj.name}**\n"
        
    await message.answer(text, parse_mode="Markdown", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))

@router.message(F.text == "📝 Baholash")
async def start_grade(message: Message, state: FSMContext, session: AsyncSession, user: User):
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    if not teacher_profile:
        await message.answer("❌ Profil xatosi.", reply_markup=teacher.get_main_menu())
        return

    stmt = select(Class).join(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher_profile.id).distinct()
    result = await session.execute(stmt)
    classes = result.scalars().all()
    
    if not classes:
        await message.answer("📭 Sizga sinflar biriktirilmagan.", reply_markup=teacher.get_main_menu())
        return

    await message.answer("Sinfni tanlang:", reply_markup=school_admin.get_classes_keyboard(classes))
    await state.set_state(GradeStates.waiting_for_class_id)

@router.message(F.text == "✅ Davomat qilish")
async def start_attendance(message: Message, state: FSMContext, session: AsyncSession, user: User):
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    if not teacher_profile:
        await message.answer("❌ Profil xatosi.", reply_markup=teacher.get_main_menu())
        return

    stmt = select(Class).join(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher_profile.id).distinct()
    result = await session.execute(stmt)
    classes = result.scalars().all()
    
    if not classes:
        await message.answer("📭 Sizga sinflar biriktirilmagan.", reply_markup=teacher.get_main_menu())
        return

    await message.answer("Davomat uchun sinfni tanlang:", reply_markup=school_admin.get_classes_keyboard(classes, callback_prefix="att_cls"))
    await state.set_state(AttendanceStates.waiting_for_class_id)

@router.message(F.text == "📖 Uyga vazifa berish")
async def start_homework(message: Message, state: FSMContext, session: AsyncSession, user: User):
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    if not teacher_profile:
        await message.answer("❌ Profil xatosi.", reply_markup=teacher.get_main_menu())
        return

    stmt = select(Class).join(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher_profile.id).distinct()
    result = await session.execute(stmt)
    classes = result.scalars().all()
    
    if not classes:
        await message.answer("📭 Sizga sinflar biriktirilmagan.", reply_markup=teacher.get_main_menu())
        return

    await message.answer("Uyga vazifa uchun sinfni tanlang:", reply_markup=school_admin.get_classes_keyboard(classes, callback_prefix="hw_cls"))
    await state.set_state(HomeworkStates.waiting_for_class_id)

@router.message(F.text == "ℹ️ O'quvchi ma'lumotlari")
async def start_student_info(message: Message, state: FSMContext, session: AsyncSession, user: User):
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    if not teacher_profile:
        await message.answer("❌ Profil xatosi.", reply_markup=teacher.get_main_menu())
        return

    stmt = select(Class).join(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher_profile.id).distinct()
    result = await session.execute(stmt)
    classes = result.scalars().all()
    
    if not classes:
        await message.answer("📭 Sizga sinflar biriktirilmagan.", reply_markup=teacher.get_main_menu())
        return

    await message.answer("Ma'lumot olish uchun sinfni tanlang:", reply_markup=school_admin.get_classes_keyboard(classes, callback_prefix="info_cls"))
    await state.set_state(StudentInfoStates.waiting_for_class_id)


@router.message(F.text == "📊 Jurnalni yuklash")
async def start_export(message: Message, state: FSMContext, session: AsyncSession, user: User):
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    if not teacher_profile:
        await message.answer("❌ Profil xatosi.", reply_markup=teacher.get_main_menu())
        return

    stmt = select(Class).join(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher_profile.id).distinct()
    result = await session.execute(stmt)
    classes = result.scalars().all()
    
    if not classes:
        await message.answer("📭 Sizga sinflar biriktirilmagan.", reply_markup=teacher.get_main_menu())
        return
        
    await message.answer("Jurnalni yuklash uchun sinfni tanlang:", reply_markup=school_admin.get_classes_keyboard(classes))
    await state.set_state(ExportStates.waiting_for_class_id)

@router.message(F.text == "❌ Bekor qilish")
async def cancel_action(message: Message, state: FSMContext, user: User):
    await state.clear()
    await message.answer("Amal bekor qilindi.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))

@router.message(F.text == "⬅️ School Admin Menu")
async def back_to_school_admin_from_teacher(message: Message, state: FSMContext, user: User):
    # This handler is specific for teacher.py but needs to return to School Admin menu
    # It assumes the user is at least School Admin
    await state.update_data(impersonated_teacher_user_id=None)
    
    is_super = user.role == UserRole.SUPER_ADMIN.value
    from keyboards import school_admin as sa_kb
    await message.answer("Maktab Admin menyusiga qaytildi.", reply_markup=sa_kb.get_main_menu(is_super_admin=is_super))

@router.callback_query(ImpersonateStudentStates.waiting_for_class_id, F.data.startswith("god_stud_cls_"))
async def process_god_stud_class(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    class_id = int(callback.data.split("_")[-1])
    
    stmt = select(User).join(StudentProfile).where(StudentProfile.class_id == class_id)
    result = await session.execute(stmt)
    students = result.scalars().all()
    
    if not students:
        await callback.message.answer("⚠️ Sinfda o'quvchilar yo'q.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
        await state.clear()
        return

    await callback.message.answer("Kirish uchun o'quvchini tanlang:", reply_markup=teacher.get_students_keyboard(students, callback_prefix="god_stud"))
    await callback.answer()

@router.callback_query(F.data.startswith("god_stud_"))
async def process_god_stud_select(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    student_user_id = int(callback.data.split("_")[-1])
    
    # Verify student exists
    student_user = await session.get(User, student_user_id)
    if not student_user:
        await callback.message.answer("O'quvchi topilmadi.")
        return
        
    await state.update_data(impersonated_student_user_id=student_user_id)
    
    from keyboards import student as s_kb
    await callback.message.answer(f"👨‍🎓 **{student_user.full_name}** sifatida kirdingiz.", parse_mode="Markdown", reply_markup=s_kb.get_main_menu(is_impersonating=True))
    await callback.answer()

# --- Process Handlers (Grading) ---

@router.callback_query(GradeStates.waiting_for_class_id, F.data.startswith("class_"))
async def process_grade_class(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    class_id = int(callback.data.split("_")[-1])
    await state.update_data(class_id=class_id)
    
    teacher_profile = await get_current_teacher_profile(state, session, user)

    stmt = select(Subject).join(TeachingAssignment).where(
        TeachingAssignment.teacher_id == teacher_profile.id,
        TeachingAssignment.class_id == class_id
    )
    result = await session.execute(stmt)
    subjects = result.scalars().all()
    
    await callback.message.answer("Fanni tanlang:", reply_markup=school_admin.get_subjects_keyboard(subjects))
    await state.set_state(GradeStates.waiting_for_subject_id)
    await callback.answer()

@router.callback_query(GradeStates.waiting_for_subject_id, F.data.startswith("subject_"))
async def process_grade_subj(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    subject_id = int(callback.data.split("_")[-1])
    await state.update_data(subject_id=subject_id)
    
    data = await state.get_data()
    class_id = data['class_id']
    
    stmt = select(User).join(StudentProfile).where(StudentProfile.class_id == class_id)
    result = await session.execute(stmt)
    students = result.scalars().all()
    
    if not students:
        await callback.message.answer("⚠️ Sinfda o'quvchilar yo'q.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
        await state.clear()
        return

    await callback.message.answer("O'quvchini tanlang:", reply_markup=teacher.get_students_keyboard(students))
    await state.set_state(GradeStates.waiting_for_student_id)
    await callback.answer()

@router.callback_query(GradeStates.waiting_for_student_id, F.data.startswith("student_"))
async def process_grade_student(callback: CallbackQuery, state: FSMContext):
    student_id = int(callback.data.split("_")[-1])
    await state.update_data(student_id=student_id)
    
    await callback.message.answer("Bahoni tanlang:", reply_markup=teacher.get_grades_keyboard())
    await state.set_state(GradeStates.waiting_for_grade)
    await callback.answer()

@router.callback_query(GradeStates.waiting_for_grade, F.data.startswith("grade_"))
async def process_grade_value(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    try:
        value = int(callback.data.split("_")[-1])
        if not (1 <= value <= 5):
            raise ValueError
    except ValueError:
        await callback.message.answer("❌ Noto'g'ri baho.")
        return
        
    data = await state.get_data()
    
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    sp_stmt = select(StudentProfile).where(StudentProfile.user_id == data['student_id'])
    sp_res = await session.execute(sp_stmt)
    student_profile = sp_res.scalar_one_or_none()
    
    if not student_profile:
         await callback.message.answer("❌ Xatolik: O'quvchi profili topilmadi.")
         await state.clear()
         return

    grade = Grade(
        value=value,
        student_id=student_profile.id,
        teacher_id=teacher_profile.id,
        subject_id=data['subject_id']
    )
    session.add(grade)
    await session.commit()
    
    stud_user = await session.get(User, data['student_id'])
    stud_name = stud_user.full_name if stud_user else "Unknown"
    
    await callback.message.answer(f"✅ **{stud_name}** uchun **{value}** baho saqlandi.", parse_mode="Markdown", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
    await state.clear()
    await callback.answer()

# --- Process Handlers (Attendance) ---
@router.callback_query(AttendanceStates.waiting_for_class_id, F.data.startswith("att_cls_"))
async def process_att_class(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    class_id = int(callback.data.split("_")[-1])
    await state.update_data(class_id=class_id)
    
    teacher_profile = await get_current_teacher_profile(state, session, user)

    stmt = select(Subject).join(TeachingAssignment).where(
        TeachingAssignment.teacher_id == teacher_profile.id,
        TeachingAssignment.class_id == class_id
    )
    result = await session.execute(stmt)
    subjects = result.scalars().all()
    
    await callback.message.answer("Fanni tanlang:", reply_markup=school_admin.get_subjects_keyboard(subjects, callback_prefix="att_subj"))
    await state.set_state(AttendanceStates.waiting_for_subject_id)
    await callback.answer()

@router.callback_query(AttendanceStates.waiting_for_subject_id, F.data.startswith("att_subj_"))
async def process_att_subj(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    subject_id = int(callback.data.split("_")[-1])
    await state.update_data(subject_id=subject_id)
    
    data = await state.get_data()
    class_id = data['class_id']
    
    stmt = select(User).join(StudentProfile).where(StudentProfile.class_id == class_id)
    result = await session.execute(stmt)
    students = result.scalars().all()
    
    if not students:
        await callback.message.answer("⚠️ Sinfda o'quvchilar yo'q.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
        await state.clear()
        return

    await callback.message.answer("O'quvchini tanlang:", reply_markup=teacher.get_students_keyboard(students, callback_prefix="att_stud"))
    await state.set_state(AttendanceStates.waiting_for_student_id)
    await callback.answer()

@router.callback_query(AttendanceStates.waiting_for_student_id, F.data.startswith("att_stud_"))
async def process_att_student(callback: CallbackQuery, state: FSMContext):
    student_id = int(callback.data.split("_")[-1])
    await state.update_data(student_id=student_id)
    
    await callback.message.answer("O'quvchi darsdami?", reply_markup=teacher.get_attendance_keyboard())
    await callback.answer()

@router.callback_query(AttendanceStates.waiting_for_student_id, F.data.startswith("att_"))
async def process_att_value(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    is_present = True if callback.data == "att_present" else False
    
    data = await state.get_data()
    
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    sp_stmt = select(StudentProfile).where(StudentProfile.user_id == data['student_id'])
    sp_res = await session.execute(sp_stmt)
    student_profile = sp_res.scalar_one_or_none()
    
    if not student_profile:
         await callback.message.answer("❌ Xatolik.")
         await state.clear()
         return

    att = Attendance(
        student_id=student_profile.id,
        teacher_id=teacher_profile.id,
        subject_id=data['subject_id'],
        is_present=is_present
    )
    session.add(att)
    await session.commit()
    
    stud_user = await session.get(User, data['student_id'])
    status = "Bor" if is_present else "Yo'q"
    
    await callback.message.answer(f"✅ {stud_user.full_name}: **{status}**", parse_mode="Markdown")
    # Loop back to student selection? Or Finish? For now, finish.
    await callback.message.answer("Davomat saqlandi.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
    await state.clear()
    await callback.answer()

# --- Process Handlers (Homework) ---
@router.callback_query(HomeworkStates.waiting_for_class_id, F.data.startswith("hw_cls_"))
async def process_hw_class(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    class_id = int(callback.data.split("_")[-1])
    await state.update_data(class_id=class_id)
    
    teacher_profile = await get_current_teacher_profile(state, session, user)

    stmt = select(Subject).join(TeachingAssignment).where(
        TeachingAssignment.teacher_id == teacher_profile.id,
        TeachingAssignment.class_id == class_id
    )
    result = await session.execute(stmt)
    subjects = result.scalars().all()
    
    await callback.message.answer("Fanni tanlang:", reply_markup=school_admin.get_subjects_keyboard(subjects, callback_prefix="hw_subj"))
    await state.set_state(HomeworkStates.waiting_for_subject_id)
    await callback.answer()

@router.callback_query(HomeworkStates.waiting_for_subject_id, F.data.startswith("hw_subj_"))
async def process_hw_subj(callback: CallbackQuery, state: FSMContext):
    subject_id = int(callback.data.split("_")[-1])
    await state.update_data(subject_id=subject_id)
    
    await callback.message.answer("Uyga vazifa matnini kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(HomeworkStates.waiting_for_description)
    await callback.answer()

@router.message(HomeworkStates.waiting_for_description)
async def process_hw_desc(message: Message, state: FSMContext, session: AsyncSession, user: User):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
        return

    description = message.text
    data = await state.get_data()
    
    teacher_profile = await get_current_teacher_profile(state, session, user)
    
    hw = Homework(
        class_id=data['class_id'],
        subject_id=data['subject_id'],
        teacher_id=teacher_profile.id,
        description=description,
        due_date=datetime.now() # Simplify for MVP
    )
    session.add(hw)
    await session.commit()
    
    await message.answer("✅ Uyga vazifa muvaffaqiyatli yuklandi.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
    await state.clear()

# --- Process Handlers (Student Info for Teacher) ---
@router.callback_query(StudentInfoStates.waiting_for_class_id, F.data.startswith("info_cls_"))
async def process_info_class(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    class_id = int(callback.data.split("_")[-1])
    
    stmt = select(User).join(StudentProfile).where(StudentProfile.class_id == class_id)
    result = await session.execute(stmt)
    students = result.scalars().all()
    
    if not students:
        await callback.message.answer("⚠️ Sinfda o'quvchilar yo'q.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
        await state.clear()
        return

    text = f"ℹ️ **Sinf o'quvchilari:**\n\n"
    for s in students:
        text += f"👤 {s.full_name} (ID: `{s.id}`)\n"
    
    await callback.message.answer(text, parse_mode="Markdown", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
    await state.clear()
    await callback.answer()

# --- Process Handlers (Export) ---

@router.callback_query(ExportStates.waiting_for_class_id, F.data.startswith("class_"))
async def process_export_class(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    class_id = int(callback.data.split("_")[-1])
    await state.update_data(class_id=class_id)
    
    teacher_profile = await get_current_teacher_profile(state, session, user)

    stmt = select(Subject).join(TeachingAssignment).where(
        TeachingAssignment.teacher_id == teacher_profile.id,
        TeachingAssignment.class_id == class_id
    )
    result = await session.execute(stmt)
    subjects = result.scalars().all()
    
    await callback.message.answer("Fanni tanlang:", reply_markup=school_admin.get_subjects_keyboard(subjects))
    await state.set_state(ExportStates.waiting_for_subject_id)
    await callback.answer()

@router.callback_query(ExportStates.waiting_for_subject_id, F.data.startswith("subject_"))
async def process_export_subj(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    subject_id = int(callback.data.split("_")[-1])
    data = await state.get_data()
    class_id = data['class_id']
    
    # Fetch data
    # Need complex join to get User.full_name via StudentProfile
    stmt = select(Grade).join(StudentProfile).join(User).where(
        Grade.subject_id == subject_id,
        StudentProfile.class_id == class_id
    ).options(selectinload(Grade.student).selectinload(StudentProfile.user))
    
    result = await session.execute(stmt)
    grades = result.scalars().all()
    
    if not grades:
        await callback.message.answer("⚠️ Baholar topilmadi.", reply_markup=teacher.get_main_menu(is_impersonating=user.role != UserRole.TEACHER.value))
        await state.clear()
        return

    # Create Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Grades"
    ws.append(["Student Name", "Date", "Grade", "Comment"])
    
    for g in grades:
        # Check if student/user loaded correctly
        s_name = "Unknown"
        if g.student and g.student.user:
            s_name = g.student.user.full_name
            
        ws.append([s_name, g.date.strftime("%Y-%m-%d"), g.value, g.comment or ""])
        
    filename = f"grades_{class_id}_{subject_id}.xlsx"
    wb.save(filename)
    
    # Send file
    file = FSInputFile(filename)
    await callback.message.answer_document(file, caption="📊 Baholar jurnali")
    
    # Cleanup
    os.remove(filename)
    await state.clear()
    await callback.answer()
