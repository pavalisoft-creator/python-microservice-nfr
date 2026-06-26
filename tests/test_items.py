"""Tests for Items CRUD endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_and_get_item(client: AsyncClient, auth_headers: dict):
    resp = await client.post(
        "/api/v1/items/",
        json={"name": "Test Item", "description": "A test item"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    item = resp.json()
    assert item["name"] == "Test Item"
    item_id = item["id"]

    resp = await client.get(f"/api/v1/items/{item_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == item_id


@pytest.mark.asyncio
async def test_list_items(client: AsyncClient, auth_headers: dict):
    resp = await client.get("/api/v1/items/", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_update_item(client: AsyncClient, auth_headers: dict):
    resp = await client.post(
        "/api/v1/items/",
        json={"name": "Original"},
        headers=auth_headers,
    )
    item_id = resp.json()["id"]

    resp = await client.put(
        f"/api/v1/items/{item_id}",
        json={"name": "Updated"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Updated"


@pytest.mark.asyncio
async def test_delete_item(client: AsyncClient, auth_headers: dict):
    resp = await client.post(
        "/api/v1/items/",
        json={"name": "ToDelete"},
        headers=auth_headers,
    )
    item_id = resp.json()["id"]

    resp = await client.delete(f"/api/v1/items/{item_id}", headers=auth_headers)
    assert resp.status_code == 204

    resp = await client.get(f"/api/v1/items/{item_id}", headers=auth_headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_items_require_auth(client: AsyncClient):
    resp = await client.get("/api/v1/items/")
    assert resp.status_code in (401, 403)


@pytest.mark.asyncio
async def test_item_not_found(client: AsyncClient, auth_headers: dict):
    resp = await client.get("/api/v1/items/nonexistent-id", headers=auth_headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_create_item_validation(client: AsyncClient, auth_headers: dict):
    resp = await client.post(
        "/api/v1/items/",
        json={"name": ""},
        headers=auth_headers,
    )
    assert resp.status_code == 422
