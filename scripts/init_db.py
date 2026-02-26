import asyncio
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.models.base import Base
from app.models import User, Account, Transaction, Category, Payment, VirtualCard, Invoice
from app.core.security import get_password_hash
from app.core.constants import DEFAULT_CATEGORIES


async def init_db():
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("Database tables created successfully!")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_db())