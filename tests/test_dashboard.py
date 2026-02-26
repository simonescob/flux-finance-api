import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_dashboard_unauthorized(client: AsyncClient):
    response = await client.get("/api/v1/dashboard/stats")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_dashboard_stats(client: AsyncClient, auth_headers: dict):
    response = await client.get(
        "/api/v1/dashboard/stats",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert "quick_stats" in data
    assert "cash_flow" in data


@pytest.fixture
async def auth_headers(client: AsyncClient) -> dict:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "dashboard@example.com",
            "password": "TestPassword123",
            "full_name": "Dashboard User",
        },
    )
    
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "dashboard@example.com",
            "password": "TestPassword123",
        },
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}