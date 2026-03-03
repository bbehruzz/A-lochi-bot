from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.models import User, UserRole, School, Class, TeacherProfile, StudentProfile, Subject, TeachingAssignment
from keyboards import school_admin, common

router = Router()

from utils.context import get_current_school_id

def is_school_admin(message: Message, role: str | None) -> bool:
    # Allow Super Admin to access School Admin handlers
    return role == UserRole.SCHOOL_ADMIN.value or role == UserRole.SUPER_ADMIN.value

router.message.filter(is_school_admin)
# Filter for callbacks: allow if role is school_admin OR super_admin
router.callback_query.filter(lambda c, role: role == UserRole.SCHOOL_ADMIN.value or role == UserRole.SUPER_ADMIN.value)

@router.message(F.text == "👨‍🏫 O'qituvchi sifatida kirish")
async def start_impersonate_teacher(message: Message, state: FSMContext, session: AsyncSession, user: User):
    school_id = await get_current_school_id(state, user)
    if not school_id:
        await message.answer("Maktab tanlanmagan.")
        return

    stmt = select(User).where(User.school_id == school_id, User.role == UserRole.TEACHER.value)
    result = await session.execute(stmt)
    teachers = result.scalars().all()
    
    if not teachers:
        await message.answer("O'qituvchilar topilmadi.", reply_markup=school_admin.get_main_menu(is_super_admin=(user.role == UserRole.SUPER_ADMIN.value)))
        return
        
    await message.answer("Kirish uchun o'qituvchini tanlang:", reply_markup=school_admin.get_teachers_keyboard(teachers, callback_prefix="god_teach"))

@router.callback_query(F.data.startswith("god_teach_"))
async def process_god_teach_select(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    teacher_user_id = int(callback.data.split("_")[-1])
    
    # Verify teacher exists
    teacher = await session.get(User, teacher_user_id)
    if not teacher:
        await callback.message.answer("O'qituvchi topilmadi.")
        return
        
    await state.update_data(impersonated_teacher_user_id=teacher_user_id)
    
    from keyboards import teacher as t_kb
    await callback.message.answer(f"👨‍🏫 **{teacher.full_name}** sifatida kirdingiz.", parse_mode="Markdown", reply_markup=t_kb.get_main_menu(is_impersonating=True))
    await callback.answer()

@router.message(F.text == "⬅️ School Admin Menu")
async def back_to_school_admin(message: Message, state: FSMContext, user: User):
    # Clear teacher impersonation only
    await state.update_data(impersonated_teacher_user_id=None)
    
    is_super = user.role == UserRole.SUPER_ADMIN.value
    await message.answer("Maktab Admin menyusiga qaytildi.", reply_markup=school_admin.get_main_menu(is_super_admin=is_super))

class CreateClassStates(StatesGroup):
    waiting_for_name = State()

class CreateSubjectStates(StatesGroup):
    waiting_for_name = State()

class AddUserStates(StatesGroup):
    waiting_for_id = State()
    waiting_for_name = State()
    waiting_for_class_id = State()
    role = State()

class AssignTeacherStates(StatesGroup):
    waiting_for_teacher_id = State()
    waiting_for_class_id = State()
    waiting_for_subject_id = State()

class BroadcastStates(StatesGroup):
    waiting_for_message = State()

# --- Main Menu Handlers ---

@router.message(F.text == "➕ Sinf yaratish")
async def start_create_class(message: Message, state: FSMContext):
    await message.answer("Sinf nomini kiriting (masalan, 7A):", reply_markup=common.get_cancel_keyboard())
    await state.set_state(CreateClassStates.waiting_for_name)

@router.message(F.text == "➕ Fan yaratish")
async def start_create_subject(message: Message, state: FSMContext):
    await message.answer("Fan nomini kiriting (masalan, Matematika):", reply_markup=common.get_cancel_keyboard())
    await state.set_state(CreateSubjectStates.waiting_for_name)

@router.message(F.text == "👨‍🏫 O'qituvchi qo'shish")
async def start_add_teacher(message: Message, state: FSMContext):
    await state.update_data(role="teacher")
    await message.answer("O'qituvchining Telegram User ID sini kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(AddUserStates.waiting_for_id)

@router.message(F.text == "👨‍🎓 O'quvchi qo'shish")
async def start_add_student(message: Message, state: FSMContext):
    await state.update_data(role="student")
    await message.answer("O'quvchining Telegram User ID sini kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(AddUserStates.waiting_for_id)

@router.message(F.text == "📋 Sinflar ro'yxati")
async def list_classes(message: Message, session: AsyncSession, user: User, state: FSMContext):
    school_id = await get_current_school_id(state, user)
    stmt = select(Class).where(Class.school_id == school_id)
    result = await session.execute(stmt)
    classes = result.scalars().all()
    
    if not classes:
        await message.answer("Sinflar ro'yxati bo'sh.", reply_markup=school_admin.get_main_menu())
        return

    text = "🏫 **Sinflar ro'yxati:**\n\n"
    for c in classes:
        text += f"🔹 {c.name} (ID: `{c.id}`)\n"
        
    await message.answer(text, parse_mode="Markdown", reply_markup=school_admin.get_main_menu())

@router.message(F.text == "📌 O'qituvchini biriktirish")
async def start_assign_teacher(message: Message, state: FSMContext, session: AsyncSession, user: User):
    school_id = await get_current_school_id(state, user)
    stmt = select(User).where(User.school_id == school_id, User.role == UserRole.TEACHER.value)
    result = await session.execute(stmt)
    teachers = result.scalars().all()
    
    if not teachers:
        await message.answer("❌ O'qituvchilar topilmadi. Avval o'qituvchi qo'shing.", reply_markup=school_admin.get_main_menu())
        return
        
    await message.answer("Ro'yxatdan o'qituvchini tanlang:", reply_markup=school_admin.get_teachers_keyboard(teachers))
    await state.set_state(AssignTeacherStates.waiting_for_teacher_id)

@router.message(F.text == "📢 E'lon berish")
async def start_broadcast(message: Message, state: FSMContext):
    await message.answer("Barcha foydalanuvchilarga yuboriladigan e'lon matnini kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(BroadcastStates.waiting_for_message)

@router.message(F.text == "ℹ️ O'qituvchi ma'lumotlari")
async def list_teachers_info(message: Message, session: AsyncSession, user: User, state: FSMContext):
    school_id = await get_current_school_id(state, user)
    stmt = select(User).where(User.school_id == school_id, User.role == UserRole.TEACHER.value)
    result = await session.execute(stmt)
    teachers = result.scalars().all()
    
    if not teachers:
        await message.answer("O'qituvchilar topilmadi.", reply_markup=school_admin.get_main_menu())
        return

    text = "👨‍🏫 **O'qituvchilar:**\n\n"
    for t in teachers:
        text += f"👤 **{t.full_name}** (ID: `{t.id}`)\n"
        # Can add more details here like assignments
        
    await message.answer(text, parse_mode="Markdown", reply_markup=school_admin.get_main_menu())

@router.message(F.text == "❌ Bekor qilish")
async def cancel_action(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Amal bekor qilindi.", reply_markup=school_admin.get_main_menu())

# --- Process Handlers ---

@router.message(CreateClassStates.waiting_for_name)
async def process_class_name(message: Message, state: FSMContext, session: AsyncSession, user: User):
    if message.text == "❌ Bekor qilish": 
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=school_admin.get_main_menu())
        return

    name = message.text
    school_id = await get_current_school_id(state, user)
    stmt = select(Class).where(Class.name == name, Class.school_id == school_id)
    existing = await session.execute(stmt)
    if existing.scalar_one_or_none():
        await message.answer("❌ Bunday nomli sinf allaqachon mavjud.", reply_markup=common.get_cancel_keyboard())
        return
        
    new_class = Class(name=name, school_id=school_id)
    session.add(new_class)
    await session.commit()
    await message.answer(f"✅ **{name}** sinfi muvaffaqiyatli yaratildi.", parse_mode="Markdown", reply_markup=school_admin.get_main_menu())
    await state.clear()

@router.message(CreateSubjectStates.waiting_for_name)
async def process_subject_name(message: Message, state: FSMContext, session: AsyncSession, user: User):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=school_admin.get_main_menu())
        return

    name = message.text
    school_id = await get_current_school_id(state, user)
    stmt = select(Subject).where(Subject.name == name, Subject.school_id == school_id)
    existing = await session.execute(stmt)
    if existing.scalar_one_or_none():
        await message.answer("❌ Bunday nomli fan allaqachon mavjud.", reply_markup=common.get_cancel_keyboard())
        return
        
    session.add(Subject(name=name, school_id=school_id))
    await session.commit()
    await message.answer(f"✅ **{name}** fani muvaffaqiyatli yaratildi.", parse_mode="Markdown", reply_markup=school_admin.get_main_menu())
    await state.clear()

@router.message(AddUserStates.waiting_for_id)
async def process_user_id(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=school_admin.get_main_menu())
        return

    try:
        user_id = int(message.text)
    except ValueError:
        await message.answer("❌ Noto'g'ri ID. Iltimos, raqam kiriting.", reply_markup=common.get_cancel_keyboard())
        return
    await state.update_data(user_id=user_id)
    await message.answer("Foydalanuvchi F.I.Sh. ni kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(AddUserStates.waiting_for_name)

@router.message(AddUserStates.waiting_for_name)
async def process_user_name(message: Message, state: FSMContext, session: AsyncSession, user: User):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=school_admin.get_main_menu())
        return

    full_name = message.text
    await state.update_data(full_name=full_name)
    data = await state.get_data()
    school_id = await get_current_school_id(state, user)
    
    if data['role'] == "student":
        stmt = select(Class).where(Class.school_id == school_id)
        result = await session.execute(stmt)
        classes = result.scalars().all()
        
        if not classes:
            await message.answer("❌ Sinflar topilmadi. Avval sinf yarating.", reply_markup=school_admin.get_main_menu())
            await state.clear()
            return
            
        await message.answer("O'quvchi uchun sinfni tanlang:", reply_markup=school_admin.get_classes_keyboard(classes))
        await state.set_state(AddUserStates.waiting_for_class_id)
    else:
        new_user_id = data['user_id']
        u = await session.get(User, new_user_id)
        if not u:
            u = User(id=new_user_id, full_name=full_name, role=UserRole.TEACHER.value, school_id=school_id)
            session.add(u)
        else:
            u.role = UserRole.TEACHER.value
            u.school_id = school_id
            u.full_name = full_name
        
        tp = await session.execute(select(TeacherProfile).where(TeacherProfile.user_id == new_user_id))
        if not tp.scalar_one_or_none():
            session.add(TeacherProfile(user_id=new_user_id))
            
        await session.commit()
        await message.answer(f"✅ O'qituvchi **{full_name}** muvaffaqiyatli qo'shildi.", parse_mode="Markdown", reply_markup=school_admin.get_main_menu())
        await state.clear()

@router.callback_query(AddUserStates.waiting_for_class_id, F.data.startswith("class_"))
async def process_class_select(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    class_id = int(callback.data.split("_")[-1])
    data = await state.get_data()
    new_user_id = data['user_id']
    full_name = data['full_name']
    school_id = await get_current_school_id(state, user)
    
    u = await session.get(User, new_user_id)
    if not u:
        u = User(id=new_user_id, full_name=full_name, role=UserRole.STUDENT.value, school_id=school_id)
        session.add(u)
    else:
        u.role = UserRole.STUDENT.value
        u.school_id = school_id
        u.full_name = full_name
        
    sp_res = await session.execute(select(StudentProfile).where(StudentProfile.user_id == new_user_id))
    existing_sp = sp_res.scalar_one_or_none()
    
    if not existing_sp:
        session.add(StudentProfile(user_id=new_user_id, class_id=class_id))
    else:
        existing_sp.class_id = class_id
        
    await session.commit()
    
    # Get class name for confirmation
    cls = await session.get(Class, class_id)
    cls_name = cls.name if cls else str(class_id)
    
    await callback.message.answer(f"✅ O'quvchi **{full_name}** **{cls_name}** sinfiga qo'shildi.", parse_mode="Markdown", reply_markup=school_admin.get_main_menu())
    await state.clear()
    await callback.answer()

@router.callback_query(AssignTeacherStates.waiting_for_teacher_id, F.data.startswith("teacher_"))
async def process_assign_teacher_select(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    teacher_id = int(callback.data.split("_")[-1])
    await state.update_data(teacher_id=teacher_id)
    school_id = await get_current_school_id(state, user)
    
    stmt = select(Class).where(Class.school_id == school_id)
    result = await session.execute(stmt)
    classes = result.scalars().all()
    
    await callback.message.answer("Sinfni tanlang:", reply_markup=school_admin.get_classes_keyboard(classes))
    await state.set_state(AssignTeacherStates.waiting_for_class_id)
    await callback.answer()

@router.callback_query(AssignTeacherStates.waiting_for_class_id, F.data.startswith("class_"))
async def process_assign_class_select(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User):
    class_id = int(callback.data.split("_")[-1])
    await state.update_data(class_id=class_id)
    school_id = await get_current_school_id(state, user)
    
    stmt = select(Subject).where(Subject.school_id == school_id)
    result = await session.execute(stmt)
    subjects = result.scalars().all()
    
    await callback.message.answer("Fanni tanlang:", reply_markup=school_admin.get_subjects_keyboard(subjects))
    await state.set_state(AssignTeacherStates.waiting_for_subject_id)
    await callback.answer()

@router.callback_query(AssignTeacherStates.waiting_for_subject_id, F.data.startswith("subject_"))
async def process_assign_subj_select(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    subject_id = int(callback.data.split("_")[-1])
    data = await state.get_data()
    teacher_user_id = data['teacher_id']
    class_id = data['class_id']
    
    # Need to get TeacherProfile ID, not User ID
    tp_stmt = select(TeacherProfile).where(TeacherProfile.user_id == teacher_user_id)
    tp_res = await session.execute(tp_stmt)
    tp = tp_res.scalar_one_or_none()
    
    if not tp:
        await callback.message.answer("❌ Xatolik: O'qituvchi profili topilmadi.", reply_markup=school_admin.get_main_menu())
        await state.clear()
        return

    # Check if assignment exists
    existing_stmt = select(TeachingAssignment).where(
        TeachingAssignment.teacher_id == tp.id,
        TeachingAssignment.class_id == class_id,
        TeachingAssignment.subject_id == subject_id
    )
    existing = await session.execute(existing_stmt)
    if existing.scalar_one_or_none():
         await callback.message.answer("⚠️ Bu biriktirish allaqachon mavjud.", reply_markup=school_admin.get_main_menu())
         await state.clear()
         return

    assign = TeachingAssignment(teacher_id=tp.id, class_id=class_id, subject_id=subject_id)
    session.add(assign)
    await session.commit()
    
    await callback.message.answer("✅ O'qituvchi muvaffaqiyatli biriktirildi.", reply_markup=school_admin.get_main_menu())
    await state.clear()
    await callback.answer()

@router.message(BroadcastStates.waiting_for_message)
async def process_broadcast(message: Message, state: FSMContext, session: AsyncSession, user: User, bot: Bot):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=school_admin.get_main_menu())
        return

    text = message.text
    school_id = await get_current_school_id(state, user)
    stmt = select(User).where(User.school_id == school_id)
    result = await session.execute(stmt)
    users = result.scalars().all()
    
    count = 0
    for u in users:
        if u.id != message.from_user.id:
            try:
                await bot.send_message(chat_id=u.id, text=f"📢 **Ma'muriyatdan e'lon:**\n\n{text}", parse_mode="Markdown")
                count += 1
            except Exception:
                pass
                
    await message.answer(f"✅ E'lon {count} ta foydalanuvchiga yuborildi.", reply_markup=school_admin.get_main_menu())
    await state.clear()
