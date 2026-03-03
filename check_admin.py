import asyncio
from sqlalchemy import select
from database.engine import get_session
from database.models import User
from config import settings

async def check_user():
    username = "darknionium"
    admin_id = settings.SUPER_ADMIN_ID
    
    print(f"Checking for username: {username}")
    print(f"Checking for ID: {admin_id}")
    
    async for session in get_session():
        # Check by username
        stmt = select(User).where(User.username == username)
        result = await session.execute(stmt)
        user_by_name = result.scalar_one_or_none()
        
        if user_by_name:
            print(f"✅ User found by username: ID={user_by_name.id}, Role={user_by_name.role}")
        else:
            print("❌ User not found by username.")

        # Check by ID
        stmt = select(User).where(User.id == admin_id)
        result = await session.execute(stmt)
        user_by_id = result.scalar_one_or_none()
        
        if user_by_id:
             print(f"✅ User found by ID ({admin_id}): Username={user_by_id.username}, Role={user_by_id.role}")
        else:
             print(f"❌ User with ID {admin_id} not found in database yet (will be created on /start).")

if __name__ == "__main__":
    asyncio.run(check_user())
