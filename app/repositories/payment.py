from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.models.payment import Payment
from app.repositories.base import BaseRepository


class PaymentRepository(BaseRepository[Payment]):
    def __init__(self, session: AsyncSession):
        super().__init__(Payment, session)

    async def get_by_sender_account(
        self,
        account_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Payment]:
        result = await self.session.execute(
            select(Payment)
            .where(Payment.sender_account_id == account_id)
            .order_by(Payment.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_recipient_account(
        self,
        account_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Payment]:
        result = await self.session.execute(
            select(Payment)
            .where(Payment.recipient_account_id == account_id)
            .order_by(Payment.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())