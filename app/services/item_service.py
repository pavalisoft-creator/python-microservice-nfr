"""Business logic for Items — demonstrates caching, logging, and circuit breaker usage."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.item import Item
from app.services.cache import get_cache

logger = get_logger(__name__)
_cache = get_cache()


async def list_items(db: AsyncSession) -> list[Item]:
    result = await db.execute(select(Item).order_by(Item.created_at.desc()))
    return list(result.scalars().all())


async def get_item(db: AsyncSession, item_id: str) -> Item | None:
    cached = await _cache.get(f"item:{item_id}")
    if cached is not None:
        logger.debug("cache_hit", item_id=item_id)
        return Item(**cached)

    item = await db.get(Item, item_id)
    if item is not None:
        await _cache.set(
            f"item:{item_id}",
            {"id": item.id, "name": item.name, "description": item.description},
        )
    return item


async def create_item(db: AsyncSession, name: str, description: str | None = None) -> Item:
    item = Item(name=name, description=description)
    db.add(item)
    await db.flush()
    logger.info("item_created", item_id=item.id, name=name)
    return item


async def update_item(
    db: AsyncSession, item_id: str, name: str | None = None, description: str | None = None
) -> Item | None:
    item = await db.get(Item, item_id)
    if item is None:
        return None
    if name is not None:
        item.name = name
    if description is not None:
        item.description = description
    await db.flush()
    await _cache.delete(f"item:{item_id}")
    logger.info("item_updated", item_id=item_id)
    return item


async def delete_item(db: AsyncSession, item_id: str) -> bool:
    item = await db.get(Item, item_id)
    if item is None:
        return False
    await db.delete(item)
    await db.flush()
    await _cache.delete(f"item:{item_id}")
    logger.info("item_deleted", item_id=item_id)
    return True
