from datetime import date
from typing import Optional
from decimal import Decimal
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.repositories.base import BaseRepository


class TransactionRepository(BaseRepository[Transaction]):
    def __init__(self, session: AsyncSession):
        super().__init__(Transaction, session)

    async def get_by_account(
        self,
        account_id: UUID,
        skip: int = 0,
        limit: int = 20,
        transaction_type: Optional[TransactionType] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[Transaction]:
        query = select(Transaction).where(
            Transaction.account_id == account_id,
            Transaction.is_deleted == False,
        )
        
        if transaction_type:
            query = query.where(Transaction.type == transaction_type)
        
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)
        
        query = query.order_by(Transaction.transaction_date.desc())
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_totals_by_account(
        self,
        account_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> dict[str, Decimal]:
        query = select(
            Transaction.type,
            func.sum(Transaction.amount).label("total"),
        ).where(
            Transaction.account_id == account_id,
            Transaction.is_deleted == False,
            Transaction.status == TransactionStatus.COMPLETED,
        )
        
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)
        
        query = query.group_by(Transaction.type)
        
        result = await self.session.execute(query)
        
        totals = {"income": Decimal("0.00"), "expenses": Decimal("0.00")}
        for row in result:
            if row.type == TransactionType.INCOME:
                totals["income"] = row.total or Decimal("0.00")
            else:
                totals["expenses"] = row.total or Decimal("0.00")
        
        return totals

    async def count_by_account(self, account_id: UUID) -> int:
        query = select(func.count()).select_from(Transaction).where(
            Transaction.account_id == account_id,
            Transaction.is_deleted == False,
        )
        result = await self.session.execute(query)
        return result.scalar() or 0