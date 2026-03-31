import httpx
import pytest

BASE_URL = "http://localhost:8006"


@pytest.fixture
def base_url() -> str:
    return BASE_URL


@pytest.fixture
async def client():
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=10.0) as c:
        yield c
