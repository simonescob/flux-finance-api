from datetime import datetime, date
from typing import Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.invoice import Invoice, InvoiceStatus
from app.repositories.invoice import InvoiceRepository
from app.core.exceptions import NotFoundException, BadRequestException


class InvoiceService:
    def __init__(self, session: AsyncSession):
        self.invoice_repo = InvoiceRepository(session)

    async def create_invoice(
        self,
        user: User,
        client_name: str,
        client_email: str,
        amount: Decimal,
        due_date: date,
        description: Optional[str] = None,
    ) -> Invoice:
        invoice_number = await self.invoice_repo.get_next_invoice_number()
        
        invoice = await self.invoice_repo.create({
            "user_id": user.id,
            "invoice_number": invoice_number,
            "client_name": client_name,
            "client_email": client_email,
            "amount": amount,
            "description": description,
            "due_date": due_date,
            "status": InvoiceStatus.PENDING,
        })
        
        return invoice

    async def get_invoices(
        self,
        user: User,
        page: int = 1,
        page_size: int = 20,
        status: Optional[InvoiceStatus] = None,
    ) -> tuple[list[Invoice], int]:
        skip = (page - 1) * page_size
        invoices = await self.invoice_repo.get_by_user(user.id, skip, page_size, status)
        
        return invoices, len(invoices)

    async def update_invoice(
        self,
        user: User,
        invoice_id: str,
        data: dict,
    ) -> Invoice:
        invoice = await self.invoice_repo.get_by_id(invoice_id)
        
        if not invoice:
            raise NotFoundException("Invoice", invoice_id)
        
        return await self.invoice_repo.update(invoice_id, data)

    async def mark_as_paid(self, user: User, invoice_id: str) -> Invoice:
        invoice = await self.invoice_repo.get_by_id(invoice_id)
        
        if not invoice:
            raise NotFoundException("Invoice", invoice_id)
        
        return await self.invoice_repo.update(invoice_id, {
            "status": InvoiceStatus.PAID,
            "paid_at": datetime.utcnow(),
        })

    async def cancel_invoice(self, user: User, invoice_id: str) -> Invoice:
        invoice = await self.invoice_repo.get_by_id(invoice_id)
        
        if not invoice:
            raise NotFoundException("Invoice", invoice_id)
        
        return await self.invoice_repo.update(invoice_id, {"status": InvoiceStatus.CANCELLED})