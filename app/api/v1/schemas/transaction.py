from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator
from uuid import UUID
from enum import Enum
from decimal import Decimal


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


class TransactionStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class TransactionBase(BaseModel):
    amount: Decimal = Field(..., gt=0)
    description: Optional[str] = Field(None, max_length=500)
    transaction_date: date
    category_id: Optional[UUID] = None

    @field_validator('amount')
    @classmethod
    def validate_amount_precision(cls, v: Decimal) -> Decimal:
        if v.as_tuple().exponent < -2:
            raise ValueError('Amount must have at most 2 decimal places')
        return v


class TransactionCreate(TransactionBase):
    type: TransactionType


class TransactionUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0)
    description: Optional[str] = Field(None, max_length=500)
    transaction_date: Optional[date] = None
    category_id: Optional[UUID] = None

    @field_validator('amount')
    @classmethod
    def validate_amount_precision(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        if v is not None and v.as_tuple().exponent < -2:
            raise ValueError('Amount must have at most 2 decimal places')
        return v


class CategorizeRequest(BaseModel):
    category_id: UUID


class TransactionResponse(TransactionBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    account_id: UUID
    type: TransactionType
    status: TransactionStatus
    created_at: datetime
    updated_at: datetime


class TransactionListResponse(BaseModel):
    items: list[TransactionResponse]
    total: int
    page: int
    page_size: int