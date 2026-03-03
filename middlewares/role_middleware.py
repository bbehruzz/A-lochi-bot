from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from sqlalchemy import select
from database.engine import AsyncSessionLocal
from database.models import User

class RoleMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        
        user_obj = getattr(event, "from_user", None)
        if not user_obj:
            return await handler(event, data)
            
        # We need to use a session to fetch user
        # Since DbSessionMiddleware runs before this (hopefully), we can use data['session']
        # But if we rely on order, we must ensure order.
        # Alternatively, create a new session just for this check if session is not in data.
        
        session = data.get("session")
        if session:
            stmt = select(User).where(User.id == user_obj.id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if user:
                data["user"] = user
                data["role"] = user.role
            else:
                data["user"] = None
                data["role"] = None
        else:
             async with AsyncSessionLocal() as session:
                stmt = select(User).where(User.id == user_obj.id)
                result = await session.execute(stmt)
                user = result.scalar_one_or_none()
                
                if user:
                    data["user"] = user
                    data["role"] = user.role
                else:
                    data["user"] = None
                    data["role"] = None
        
        return await handler(event, data)
