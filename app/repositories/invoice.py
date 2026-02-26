from datetime import date
from typing import Optional
from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.models.invoice import Invoice, InvoiceStatus
from app.repositories.base import BaseRepository


class InvoiceRepository(BaseRepository[Invoice]):
    def __init__(self, session: AsyncSession):
        super().__init__(Invoice, session)

    async def get_by_user(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 20,
        status: Optional[InvoiceStatus] = None,
    ) -> list[Invoice]:
        query = select(Invoice).where(Invoice.user_id == user_id)
        
        if status:
            query = query.where(Invoice.status == status)
        
        query = query.order_by(Invoice.created_at.desc())
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_pending_totals(self, user_id: UUID) -> tuple[int, Decimal]:
        result = await self.session.execute(
            select(
                func.count(Invoice.id).label("count"),
                func.sum(Invoice.amount).label("total"),
            ).where(
                Invoice.user_id == user_id,
                Invoice.status == InvoiceStatus.PENDING,
            )
        )
        row = result.one()
        return row.count or 0, row.total or Decimal("0.00")

    async def get_next_invoice_number(self) -> str:
        result = await self.session.execute(
            select(func.count(Invoice.id))
        )
        count = result.scalar() or 0
        return f"INV-{count + 1:06d}"