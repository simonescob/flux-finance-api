from decimal import Decimal
from datetime import date
from typing import Optional
from sqlalchemy import String, Numeric, Date, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin, SoftDeleteMixin


class VirtualCard(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "virtual_cards"

    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True, nullable=False)
    card_number_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    last_four: Mapped[str] = mapped_column(String(4), nullable=False)
    spending_limit: Mapped[Decimal] = mapped_column(Numeric(precision=15, scale=2), nullable=False)
    current_spending: Mapped[Decimal] = mapped_column(Numeric(precision=15, scale=2), default=Decimal("0.00"), nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    expires_at: Mapped[date] = mapped_column(Date, nullable=False)

    account: Mapped["Account"] = relationship("Account", back_populates="virtual_cards")