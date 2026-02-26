import pytest
from datetime import date
from httpx import AsyncClient


@pytest.fixture
async def auth_headers(client: AsyncClient) -> dict:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "transaction@example.com",
            "password": "TestPassword123",
            "full_name": "Transaction User",
        },
    )
    
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "transaction@example.com",
            "password": "TestPassword123",
        },
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_list_transactions(client: AsyncClient, auth_headers: dict):
    response = await client.get(
        "/api/v1/transactions",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_create_income_transaction(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/v1/transactions",
        headers=auth_headers,
        json={
            "amount": "1000.00",
            "type": "income",
            "description": "Test income",
            "transaction_date": str(date.today()),
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == "1000.00"
    assert data["type"] == "income"


@pytest.mark.asyncio
async def test_create_expense_insufficient_funds(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/v1/transactions",
        headers=auth_headers,
        json={
            "amount": "10000.00",
            "type": "expense",
            "description": "Test expense",
            "transaction_date": str(date.today()),
        },
    )
    assert response.status_code == 400