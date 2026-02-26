from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_current_user


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()