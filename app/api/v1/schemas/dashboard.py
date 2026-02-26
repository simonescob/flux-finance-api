from datetime import date
from typing import Optional
from pydantic import BaseModel, Field
from decimal import Decimal
from enum import Enum


class CategoryType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


class QuickStats(BaseModel):
    available_balance: Decimal
    pending_invoices: int
    pending_invoices_amount: Decimal
    monthly_income: Decimal
    monthly_expenses: Decimal


class CashFlowPoint(BaseModel):
    date: date
    income: Decimal
    expenses: Decimal
    net: Decimal


class CashFlowResponse(BaseModel):
    period_start: date
    period_end: date
    total_income: Decimal
    total_expenses: Decimal
    net_cash_flow: Decimal
    daily_data: list[CashFlowPoint]


class DashboardStats(BaseModel):
    quick_stats: QuickStats
    cash_flow: CashFlowResponse


class CategoryStats(BaseModel):
    category_id: str
    category_name: str
    category_type: CategoryType
    total_amount: Decimal
    transaction_count: int
    percentage: float


class SpendingBreakdown(BaseModel):
    period_start: date
    period_end: date
    categories: list[CategoryStats]