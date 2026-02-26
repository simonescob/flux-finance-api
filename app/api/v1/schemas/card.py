from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator
from uuid import UUID
from decimal import Decimal


class VirtualCardBase(BaseModel):
    spending_limit: Decimal = Field(..., gt=0)
    name: Optional[str] = Field(None, max_length=100)

    @field_validator('spending_limit')
    @classmethod
    def validate_spending_limit_precision(cls, v: Decimal) -> Decimal:
        if v.as_tuple().exponent < -2:
            raise ValueError('Spending limit must have at most 2 decimal places')
        return v


class VirtualCardCreate(VirtualCardBase):
    pass


class VirtualCardUpdate(BaseModel):
    spending_limit: Optional[Decimal] = Field(None, gt=0)
    name: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None

    @field_validator('spending_limit')
    @classmethod
    def validate_spending_limit_precision(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        if v is not None and v.as_tuple().exponent < -2:
            raise ValueError('Spending limit must have at most 2 decimal places')
        return v


class VirtualCardResponse(VirtualCardBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    account_id: UUID
    last_four: str
    current_spending: Decimal
    is_active: bool
    expires_at: date
    created_at: datetime
    updated_at: datetime


class VirtualCardListResponse(BaseModel):
    items: list[VirtualCardResponse]
    total: int