from aiogram import Router
from .common import router as common_router
from .super_admin import router as super_admin_router
from .school_admin import router as school_admin_router
from .teacher import router as teacher_router
from .student import router as student_router

router = Router()
router.include_router(common_router)
router.include_router(super_admin_router)
router.include_router(school_admin_router)
router.include_router(teacher_router)
router.include_router(student_router)
