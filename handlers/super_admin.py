from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.models import User, UserRole, School
from config import settings
from keyboards import super_admin, common

router = Router()

# Filter: only super admin
def is_super_admin(message: Message, role: str | None) -> bool:
    return role == UserRole.SUPER_ADMIN.value or message.from_user.id == settings.SUPER_ADMIN_ID

router.message.filter(is_super_admin)
router.callback_query.filter(lambda c, role: role == UserRole.SUPER_ADMIN.value or c.from_user.id == settings.SUPER_ADMIN_ID)

class CreateSchoolStates(StatesGroup):
    waiting_for_name = State()

class AddSchoolAdminStates(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_school_id = State()

class AddSuperAdminStates(StatesGroup):
    waiting_for_user_id = State()

@router.message(F.text == "🏫 Maktab yaratish")
async def start_create_school(message: Message, state: FSMContext):
    await message.answer("Yangi maktab nomini kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(CreateSchoolStates.waiting_for_name)

@router.message(F.text == "❌ Bekor qilish")
async def cancel_action(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Amal bekor qilindi.", reply_markup=super_admin.get_main_menu())

@router.message(CreateSchoolStates.waiting_for_name)
async def process_school_name(message: Message, state: FSMContext, session: AsyncSession):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=super_admin.get_main_menu())
        return

    name = message.text
    stmt = select(School).where(School.name == name)
    result = await session.execute(stmt)
    existing = result.scalar_one_or_none()
    
    if existing:
        await message.answer("Bunday nomli maktab allaqachon mavjud. Boshqa nom kiriting.", reply_markup=common.get_cancel_keyboard())
        return

    new_school = School(name=name)
    session.add(new_school)
    await session.commit()
    await message.answer(f"✅ '{name}' maktabi muvaffaqiyatli yaratildi (ID: {new_school.id}).", reply_markup=super_admin.get_main_menu())
    await state.clear()

@router.message(F.text == "📋 Maktablar ro'yxati")
async def list_schools(message: Message, session: AsyncSession):
    stmt = select(School)
    result = await session.execute(stmt)
    schools = result.scalars().all()
    
    if not schools:
        await message.answer("Maktablar ro'yxati bo'sh.", reply_markup=super_admin.get_main_menu())
        return

    text = "🏫 **Maktablar ro'yxati:**\n\n"
    for s in schools:
        text += f"🔹 {s.name} (ID: `{s.id}`)\n"
    
    await message.answer(text, parse_mode="Markdown", reply_markup=super_admin.get_main_menu())

@router.message(F.text == "➕ Maktab adminini qo'shish")
async def start_add_school_admin(message: Message, state: FSMContext):
    await message.answer("Yangi maktab administratorining Telegram User ID sini kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(AddSchoolAdminStates.waiting_for_user_id)

@router.message(AddSchoolAdminStates.waiting_for_user_id)
async def process_admin_user_id(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish": 
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=super_admin.get_main_menu())
        return

    try:
        user_id = int(message.text)
    except ValueError:
        await message.answer("❌ Noto'g'ri ID. Iltimos, raqam kiriting.", reply_markup=common.get_cancel_keyboard())
        return
    
    await state.update_data(user_id=user_id)
    await message.answer("Administrorni biriktirish uchun maktab ID sini kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(AddSchoolAdminStates.waiting_for_school_id)

@router.message(AddSchoolAdminStates.waiting_for_school_id)
async def process_admin_school_id(message: Message, state: FSMContext, session: AsyncSession):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=super_admin.get_main_menu())
        return

    try:
        school_id = int(message.text)
    except ValueError:
        await message.answer("❌ Noto'g'ri maktab ID. Iltimos, raqam kiriting.", reply_markup=common.get_cancel_keyboard())
        return
    
    data = await state.get_data()
    user_id = data['user_id']
    
    # Check if school exists
    school = await session.get(School, school_id)
    if not school:
        await message.answer("❌ Bunday ID ga ega maktab topilmadi.", reply_markup=common.get_cancel_keyboard())
        return

    # Check if user exists
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        user = User(id=user_id, full_name="Unknown", role=UserRole.SCHOOL_ADMIN.value, school_id=school_id)
        session.add(user)
    else:
        user.role = UserRole.SCHOOL_ADMIN.value
        user.school_id = school_id
    
    await session.commit()
    await message.answer(f"✅ Foydalanuvchi `{user_id}` **{school.name}** maktabi administratori etib tayinlandi.", parse_mode="Markdown", reply_markup=super_admin.get_main_menu())
    await state.clear()

@router.message(F.text == "👑 Super Admin qo'shish")
async def start_add_super_admin(message: Message, state: FSMContext):
    await message.answer("Yangi Super Adminning Telegram User ID sini kiriting:", reply_markup=common.get_cancel_keyboard())
    await state.set_state(AddSuperAdminStates.waiting_for_user_id)

@router.message(AddSuperAdminStates.waiting_for_user_id)
async def process_super_admin_user_id(message: Message, state: FSMContext, session: AsyncSession):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Amal bekor qilindi.", reply_markup=super_admin.get_main_menu())
        return

    try:
        user_id = int(message.text)
    except ValueError:
        await message.answer("❌ Noto'g'ri ID. Iltimos, raqam kiriting.", reply_markup=common.get_cancel_keyboard())
        return

    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        user = User(id=user_id, full_name="SuperAdmin", role=UserRole.SUPER_ADMIN.value)
        session.add(user)
    else:
        user.role = UserRole.SUPER_ADMIN.value
        user.school_id = None 

    await session.commit()
    await message.answer(f"✅ Foydalanuvchi `{user_id}` Super Admin lavozimiga ko'tarildi.", parse_mode="Markdown", reply_markup=super_admin.get_main_menu())
    await state.clear()

@router.message(F.text == "🏫 Maktabni boshqarish")
async def start_impersonate_school(message: Message, session: AsyncSession):
    stmt = select(School)
    result = await session.execute(stmt)
    schools = result.scalars().all()
    
    if not schools:
        await message.answer("Maktablar topilmadi.", reply_markup=super_admin.get_main_menu())
        return
        
    await message.answer("Boshqarish uchun maktabni tanlang:", reply_markup=super_admin.get_schools_list_keyboard(schools, callback_prefix="god_school"))

@router.callback_query(F.data.startswith("god_school_"))
async def process_god_school_select(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    school_id = int(callback.data.split("_")[-1])
    school = await session.get(School, school_id)
    
    if not school:
        await callback.message.answer("Maktab topilmadi.")
        return
        
    await state.update_data(impersonated_school_id=school_id)
    # We are still super admin, but now we have context
    from keyboards import school_admin as sa_kb
    await callback.message.answer(f"🏫 **{school.name}** maktabiga admin sifatida kirdingiz.", parse_mode="Markdown", reply_markup=sa_kb.get_main_menu(is_super_admin=True))
    await callback.answer()

@router.message(F.text == "⬅️ Super Admin Menu")
async def back_to_super_admin(message: Message, state: FSMContext):
    # Clear impersonation data
    await state.update_data(impersonated_school_id=None, impersonated_teacher_user_id=None)
    await message.answer("Super Admin menyusiga qaytildi.", reply_markup=super_admin.get_main_menu())
