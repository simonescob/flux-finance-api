from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from uuid import UUID
from enum import Enum
from decimal import Decimal


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class PaymentBase(BaseModel):
    amount: Decimal = Field(..., gt=0)

    @field_validator('amount')
    @classmethod
    def validate_amount_precision(cls, v: Decimal) -> Decimal:
        if v.as_tuple().exponent < -2:
            raise ValueError('Amount must have at most 2 decimal places')
        return v
    reference: Optional[str] = Field(None, max_length=255)


class SendPaymentRequest(PaymentBase):
    recipient_email: Optional[EmailStr] = None
    recipient_account_id: Optional[UUID] = None
    scheduled_at: Optional[datetime] = None


class RequestPaymentRequest(PaymentBase):
    requester_email: EmailStr
    requester_name: str = Field(..., max_length=255)
    due_date: Optional[date] = None


class PaymentResponse(PaymentBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    sender_account_id: Optional[UUID]
    recipient_account_id: Optional[UUID]
    status: PaymentStatus
    scheduled_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class PaymentListResponse(BaseModel):
    items: list[PaymentResponse]
    total: int
    page: int
    page_size: int