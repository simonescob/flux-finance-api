from fastapi import APIRouter

from app.api.v1.endpoints import auth, dashboard, transactions, payments, cards, invoices, users


api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(transactions.router)
api_router.include_router(payments.router)
api_router.include_router(cards.router)
api_router.include_router(invoices.router)
api_router.include_router(users.router)