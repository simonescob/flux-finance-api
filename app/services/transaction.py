from datetime import date
from typing import Optional
from uuid import UUID
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.repositories.account import AccountRepository
from app.repositories.transaction import TransactionRepository
from app.core.exceptions import NotFoundException, BadRequestException, InsufficientFundsException


class TransactionService:
    def __init__(self, session: AsyncSession):
        self.account_repo = AccountRepository(session)
        self.transaction_repo = TransactionRepository(session)

    async def create_transaction(
        self,
        user: User,
        amount: Decimal,
        transaction_type: TransactionType,
        description: Optional[str],
        transaction_date: date,
        category_id: Optional[UUID] = None,
    ) -> Transaction:
        account = await self.account_repo.get_by_user_id(user.id)
        
        if not account:
            raise NotFoundException("Account", str(user.id))
        
        if transaction_type == TransactionType.EXPENSE:
            if account.available_balance < amount:
                raise InsufficientFundsException()
        
        transaction = await self.transaction_repo.create({
            "account_id": account.id,
            "amount": amount,
            "type": transaction_type,
            "description": description,
            "transaction_date": transaction_date,
            "category_id": category_id,
            "status": TransactionStatus.COMPLETED,
        })
        
        if transaction_type == TransactionType.INCOME:
            account.balance += amount
            account.available_balance += amount
        else:
            account.balance -= amount
            account.available_balance -= amount
        
        await self.account_repo.session.commit()
        
        return transaction

    async def get_transactions(
        self,
        user: User,
        page: int = 1,
        page_size: int = 20,
        transaction_type: Optional[TransactionType] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> tuple[list[Transaction], int]:
        account = await self.account_repo.get_by_user_id(user.id)
        
        if not account:
            raise NotFoundException("Account", str(user.id))
        
        skip = (page - 1) * page_size
        transactions = await self.transaction_repo.get_by_account(
            account.id,
            skip=skip,
            limit=page_size,
            transaction_type=transaction_type,
            start_date=start_date,
            end_date=end_date,
        )
        
        total = await self.transaction_repo.count_by_account(account.id)
        
        return transactions, total

    async def categorize_transaction(
        self,
        user: User,
        transaction_id: UUID,
        category_id: UUID,
    ) -> Transaction:
        transaction = await self.transaction_repo.get_by_id(transaction_id)
        
        if not transaction:
            raise NotFoundException("Transaction", str(transaction_id))
        
        return await self.transaction_repo.update(transaction_id, {"category_id": category_id})

    async def update_transaction(
        self,
        user: User,
        transaction_id: UUID,
        data: dict,
    ) -> Transaction:
        transaction = await self.transaction_repo.get_by_id(transaction_id)
        
        if not transaction:
            raise NotFoundException("Transaction", str(transaction_id))
        
        return await self.transaction_repo.update(transaction_id, data)

    async def delete_transaction(self, user: User, transaction_id: UUID) -> bool:
        transaction = await self.transaction_repo.get_by_id(transaction_id)
        
        if not transaction:
            raise NotFoundException("Transaction", str(transaction_id))
        
        transaction.is_deleted = True
        await self.transaction_repo.session.commit()
        return True