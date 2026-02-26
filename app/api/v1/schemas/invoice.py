from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from uuid import UUID
from enum import Enum
from decimal import Decimal


class InvoiceStatus(str, Enum):
    DRAFT = "draft"
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    OVERDUE = "overdue"


class InvoiceBase(BaseModel):
    client_name: str = Field(..., max_length=255)
    client_email: EmailStr
    amount: Decimal = Field(..., gt=0)
    description: Optional[str] = Field(None, max_length=1000)
    due_date: date

    @field_validator('amount')
    @classmethod
    def validate_amount_precision(cls, v: Decimal) -> Decimal:
        if v.as_tuple().exponent < -2:
            raise ValueError('Amount must have at most 2 decimal places')
        return v


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(BaseModel):
    client_name: Optional[str] = Field(None, max_length=255)
    client_email: Optional[EmailStr] = None
    amount: Optional[Decimal] = Field(None, gt=0)
    description: Optional[str] = Field(None, max_length=1000)
    due_date: Optional[date] = None
    status: Optional[InvoiceStatus] = None

    @field_validator('amount')
    @classmethod
    def validate_amount_precision(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        if v is not None and v.as_tuple().exponent < -2:
            raise ValueError('Amount must have at most 2 decimal places')
        return v


class InvoiceResponse(InvoiceBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user_id: UUID
    invoice_number: str
    status: InvoiceStatus
    paid_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class InvoiceListResponse(BaseModel):
    items: list[InvoiceResponse]
    total: int
    page: int
    page_size: int