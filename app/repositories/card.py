from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.models.virtual_card import VirtualCard
from app.repositories.base import BaseRepository


class CardRepository(BaseRepository[VirtualCard]):
    def __init__(self, session: AsyncSession):
        super().__init__(VirtualCard, session)

    async def get_by_account(self, account_id: UUID) -> list[VirtualCard]:
        result = await self.session.execute(
            select(VirtualCard)
            .where(
                VirtualCard.account_id == account_id,
                VirtualCard.is_deleted == False,
            )
            .order_by(VirtualCard.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_active_by_account(self, account_id: UUID) -> list[VirtualCard]:
        result = await self.session.execute(
            select(VirtualCard).where(
                VirtualCard.account_id == account_id,
                VirtualCard.is_active == True,
                VirtualCard.is_deleted == False,
            )
        )
        return list(result.scalars().all())