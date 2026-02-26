from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.api.v1.schemas.payment import (
    SendPaymentRequest,
    RequestPaymentRequest,
    PaymentResponse,
    PaymentListResponse,
)
from app.models.user import User
from app.core.security import get_current_user
from app.services.payment import PaymentService


router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/send", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def send_payment(
    data: SendPaymentRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = PaymentService(db)
    payment = await service.send_money(
        user=current_user,
        amount=data.amount,
        recipient_account_id=data.recipient_account_id,
        recipient_email=data.recipient_email,
        reference=data.reference,
        scheduled_at=data.scheduled_at,
    )
    return PaymentResponse.model_validate(payment)


@router.post("/request", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def request_payment(
    data: RequestPaymentRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = PaymentService(db)
    payment = await service.request_payment(
        user=current_user,
        amount=data.amount,
        requester_email=data.requester_email,
        requester_name=data.requester_name,
        reference=data.reference,
    )
    return PaymentResponse.model_validate(payment)


@router.get("", response_model=PaymentListResponse)
async def list_payments(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = PaymentService(db)
    payments, total = await service.get_payments(
        user=current_user,
        page=page,
        page_size=page_size,
    )
    return PaymentListResponse(
        items=[PaymentResponse.model_validate(p) for p in payments],
        total=total,
        page=page,
        page_size=page_size,
    )