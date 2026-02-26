from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserType
from app.repositories.user import UserRepository
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from app.core.exceptions import ConflictException, UnauthorizedException


class AuthService:
    def __init__(self, session: AsyncSession):
        self.user_repo = UserRepository(session)

    async def register(
        self,
        email: str,
        password: str,
        full_name: str,
        business_name: Optional[str] = None,
        user_type: str = "freelancer",
    ) -> User:
        if await self.user_repo.exists_by_email(email):
            raise ConflictException(f"User with email '{email}' already exists")
        
        user = await self.user_repo.create({
            "email": email,
            "password_hash": get_password_hash(password),
            "full_name": full_name,
            "business_name": business_name,
            "user_type": UserType(user_type),
        })
        
        return user

    async def login(self, email: str, password: str) -> dict[str, str]:
        user = await self.user_repo.get_by_email(email)
        
        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedException("Invalid email or password")
        
        if not user.is_active:
            raise UnauthorizedException("Account is deactivated")
        
        return {
            "access_token": create_access_token(str(user.id)),
            "refresh_token": create_refresh_token(str(user.id)),
            "token_type": "bearer",
        }