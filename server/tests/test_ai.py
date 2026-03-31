import httpx
import pytest


@pytest.mark.asyncio
async def test_ai_recommend_unauthenticated(client: httpx.AsyncClient):
    r = await client.post(
        "/api/v1/ai/recommend",
        json={
            "child_id": "00000000-0000-0000-0000-000000000000",
            "interests": ["수학"],
            "concerns": ["학습태도"],
        },
    )
    assert r.status_code == 401
