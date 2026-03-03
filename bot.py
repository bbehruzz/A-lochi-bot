import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import settings
from database.engine import init_db
from middlewares.db_middleware import DbSessionMiddleware
from middlewares.role_middleware import RoleMiddleware
from handlers import router

async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Init DB
    await init_db()
    
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()
    
    # Register middlewares
    # The order matters: DbSessionMiddleware first to provide session
    dp.message.outer_middleware(DbSessionMiddleware())
    dp.message.outer_middleware(RoleMiddleware())
    
    dp.callback_query.outer_middleware(DbSessionMiddleware())
    dp.callback_query.outer_middleware(RoleMiddleware())
    
    # Register routers
    dp.include_router(router)
    
    try:
        await dp.start_polling(bot)
    except Exception as e:
        print(f"Error during polling: {e}")

if __name__ == "__main__":
    asyncio.run(main())
