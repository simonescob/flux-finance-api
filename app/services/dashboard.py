from datetime import date, timedelta
from decimal import Decimal
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.account import AccountRepository
from app.repositories.transaction import TransactionRepository
from app.repositories.invoice import InvoiceRepository
from app.api.v1.schemas.dashboard import (
    QuickStats,
    CashFlowPoint,
    CashFlowResponse,
    DashboardStats,
)


class DashboardService:
    def __init__(self, session: AsyncSession):
        self.account_repo = AccountRepository(session)
        self.transaction_repo = TransactionRepository(session)
        self.invoice_repo = InvoiceRepository(session)

    async def get_dashboard_stats(
        self,
        user: User,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> DashboardStats:
        account = await self.account_repo.get_by_user_id(user.id)
        
        if not end_date:
            end_date = date.today()
        if not start_date:
            start_date = end_date - timedelta(days=30)
        
        totals = await self.transaction_repo.get_totals_by_account(
            account.id, start_date, end_date
        )
        
        pending_count, pending_amount = await self.invoice_repo.get_pending_totals(user.id)
        
        quick_stats = QuickStats(
            available_balance=account.available_balance if account else Decimal("0.00"),
            pending_invoices=pending_count,
            pending_invoices_amount=pending_amount,
            monthly_income=totals["income"],
            monthly_expenses=totals["expenses"],
        )
        
        cash_flow = await self._calculate_cash_flow(account.id, start_date, end_date, totals)
        
        return DashboardStats(
            quick_stats=quick_stats,
            cash_flow=cash_flow,
        )

    async def _calculate_cash_flow(
        self,
        account_id,
        start_date: date,
        end_date: date,
        totals: dict[str, Decimal],
    ) -> CashFlowResponse:
        daily_data = []
        current_date = start_date
        days = (end_date - start_date).days + 1
        
        daily_income = totals["income"] / days if days > 0 else Decimal("0.00")
        daily_expenses = totals["expenses"] / days if days > 0 else Decimal("0.00")
        
        while current_date <= end_date:
            net = daily_income - daily_expenses
            daily_data.append(CashFlowPoint(
                date=current_date,
                income=daily_income,
                expenses=daily_expenses,
                net=net,
            ))
            current_date += timedelta(days=1)
        
        return CashFlowResponse(
            period_start=start_date,
            period_end=end_date,
            total_income=totals["income"],
            total_expenses=totals["expenses"],
            net_cash_flow=totals["income"] - totals["expenses"],
            daily_data=daily_data,
        )