from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from decimal import Decimal


class VirtualCardBase(BaseModel):
    spending_limit: Decimal = Field(..., gt=0, decimal_places=2)
    name: Optional[str] = Field(None, max_length=100)


class VirtualCardCreate(VirtualCardBase):
    pass


class VirtualCardUpdate(BaseModel):
    spending_limit: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    name: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None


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