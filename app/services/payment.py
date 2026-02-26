from datetime import datetime
from typing import Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.payment import Payment, PaymentStatus
from app.repositories.account import AccountRepository
from app.repositories.payment import PaymentRepository
from app.core.exceptions import NotFoundException, InsufficientFundsException, BadRequestException


class PaymentService:
    def __init__(self, session: AsyncSession):
        self.account_repo = AccountRepository(session)
        self.payment_repo = PaymentRepository(session)

    async def send_money(
        self,
        user: User,
        amount: Decimal,
        recipient_account_id: Optional[str] = None,
        recipient_email: Optional[str] = None,
        reference: Optional[str] = None,
        scheduled_at: Optional[datetime] = None,
    ) -> Payment:
        sender_account = await self.account_repo.get_by_user_id(user.id)
        
        if not sender_account:
            raise NotFoundException("Account", str(user.id))
        
        if sender_account.available_balance < amount:
            raise InsufficientFundsException()
        
        recipient_account = None
        if recipient_account_id:
            recipient_account = await self.account_repo.get_by_id(recipient_account_id)
            if not recipient_account:
                raise NotFoundException("Account", recipient_account_id)
        
        payment = await self.payment_repo.create({
            "sender_account_id": sender_account.id,
            "recipient_account_id": recipient_account_id,
            "amount": amount,
            "reference": reference,
            "scheduled_at": scheduled_at,
            "status": PaymentStatus.PROCESSING if scheduled_at else PaymentStatus.COMPLETED,
        })
        
        if not scheduled_at:
            sender_account.balance -= amount
            sender_account.available_balance -= amount
            
            if recipient_account:
                recipient_account.balance += amount
                recipient_account.available_balance += amount
            
            await self.account_repo.session.commit()
        
        return payment

    async def request_payment(
        self,
        user: User,
        amount: Decimal,
        requester_email: str,
        requester_name: str,
        reference: Optional[str] = None,
    ) -> Payment:
        recipient_account = await self.account_repo.get_by_user_id(user.id)
        
        if not recipient_account:
            raise NotFoundException("Account", str(user.id))
        
        payment = await self.payment_repo.create({
            "recipient_account_id": recipient_account.id,
            "amount": amount,
            "reference": reference,
            "status": PaymentStatus.PENDING,
        })
        
        return payment

    async def get_payments(
        self,
        user: User,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Payment], int]:
        account = await self.account_repo.get_by_user_id(user.id)
        
        if not account:
            raise NotFoundException("Account", str(user.id))
        
        skip = (page - 1) * page_size
        sent = await self.payment_repo.get_by_sender_account(account.id, skip, page_size)
        received = await self.payment_repo.get_by_recipient_account(account.id, skip, page_size)
        
        payments = sent + received
        payments.sort(key=lambda p: p.created_at, reverse=True)
        
        return payments[:page_size], len(payments)