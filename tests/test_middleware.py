"""Tests for middleware — correlation IDs and security headers."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_correlation_id_generated(client: AsyncClient):
    resp = await client.get("/health")
    assert "x-correlation-id" in resp.headers
    assert len(resp.headers["x-correlation-id"]) > 0


@pytest.mark.asyncio
async def test_correlation_id_propagated(client: AsyncClient):
    custom_id = "test-correlation-123"
    resp = await client.get("/health", headers={"X-Correlation-ID": custom_id})
    assert resp.headers["x-correlation-id"] == custom_id


@pytest.mark.asyncio
async def test_security_headers_present(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.headers.get("x-content-type-options") == "nosniff"
    assert resp.headers.get("x-frame-options") == "DENY"
    assert "strict-transport-security" in resp.headers
