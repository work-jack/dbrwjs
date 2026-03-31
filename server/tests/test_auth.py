import httpx
import pytest


@pytest.mark.asyncio
async def test_admin_login_invalid(client: httpx.AsyncClient):
    r = await client.post(
        "/api/v1/auth/admin/login",
        json={"email": "invalid@example.com", "password": "wrong_password"},
    )
    assert r.status_code == 401
