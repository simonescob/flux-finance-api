from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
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
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    description: Optional[str] = Field(None, max_length=500)
    transaction_date: date
    category_id: Optional[UUID] = None


class TransactionCreate(TransactionBase):
    type: TransactionType


class TransactionUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    description: Optional[str] = Field(None, max_length=500)
    transaction_date: Optional[date] = None
    category_id: Optional[UUID] = None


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