from aiogram.fsm.context import FSMContext
from database.models import User, UserRole, TeacherProfile, StudentProfile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

async def get_current_school_id(state: FSMContext, user: User) -> int | None:
    """
    Returns the school_id for the current context.
    If the user is a Super Admin and has selected a school (impersonation), returns that school_id.
    Otherwise returns the user's own school_id.
    """
    if user.role == UserRole.SUPER_ADMIN.value:
        data = await state.get_data()
        return data.get("impersonated_school_id")
    return user.school_id

async def get_current_teacher_profile(state: FSMContext, session: AsyncSession, user: User) -> TeacherProfile | None:
    """
    Returns the TeacherProfile for the current context.
    If impersonating a teacher, returns that teacher's profile.
    Otherwise returns the user's own teacher profile.
    """
    data = await state.get_data()
    impersonated_teacher_user_id = data.get("impersonated_teacher_user_id")
    
    target_user_id = user.id
    if impersonated_teacher_user_id and user.role in [UserRole.SUPER_ADMIN.value, UserRole.SCHOOL_ADMIN.value]:
        target_user_id = impersonated_teacher_user_id
        
    stmt = select(TeacherProfile).where(TeacherProfile.user_id == target_user_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def get_current_student_profile(state: FSMContext, session: AsyncSession, user: User) -> StudentProfile | None:
    """
    Returns the StudentProfile for the current context.
    """
    data = await state.get_data()
    impersonated_student_user_id = data.get("impersonated_student_user_id")
    
    target_user_id = user.id
    if impersonated_student_user_id and user.role in [UserRole.SUPER_ADMIN.value, UserRole.SCHOOL_ADMIN.value, UserRole.TEACHER.value]:
        target_user_id = impersonated_student_user_id
        
    stmt = select(StudentProfile).where(StudentProfile.user_id == target_user_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()
