from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, ConfigDict
from uuid import UUID


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampSchema(BaseModel):
    created_at: datetime
    updated_at: datetime


class IDSchema(BaseModel):
    id: UUID