"""Shared test fixtures."""

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from app.db.session import engine
from app.main import app
from app.models.base import Base


@pytest.fixture(scope="session", autouse=True)
async def _setup_db():
    """Create all tables before the test session and drop them after."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(text("SELECT 1"))
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def auth_headers(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/token",
        json={"username": "admin", "password": "changeme"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
