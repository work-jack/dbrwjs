import httpx
import pytest


@pytest.mark.asyncio
async def test_search_academies(client: httpx.AsyncClient):
    r = await client.get(
        "/api/v1/academies",
        params={"lat": 37.4979, "lng": 127.0276},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    assert "items" in data["data"]


@pytest.mark.asyncio
async def test_search_with_category_filter(client: httpx.AsyncClient):
    r = await client.get(
        "/api/v1/academies",
        params={"lat": 37.4979, "lng": 127.0276, "category": "math"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    assert "items" in data["data"]


@pytest.mark.asyncio
async def test_get_categories(client: httpx.AsyncClient):
    r = await client.get("/api/v1/categories")
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    assert "items" in data["data"]
    assert isinstance(data["data"]["items"], list)


@pytest.mark.asyncio
async def test_popular_academies(client: httpx.AsyncClient):
    r = await client.get(
        "/api/v1/academies/popular",
        params={"lat": 37.4979, "lng": 127.0276},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    assert "items" in data["data"]
