"""CRUD endpoints for Items — protected by JWT authentication."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.api.schemas import ItemCreate, ItemResponse, ItemUpdate
from app.core.security import TokenPayload
from app.db.session import get_db
from app.services import item_service

router = APIRouter(prefix="/items", tags=["Items"])


@router.get("/", response_model=list[ItemResponse], summary="List all items")
async def list_items(
    db: AsyncSession = Depends(get_db),
    _user: TokenPayload = Depends(get_current_user),
) -> list[ItemResponse]:
    items = await item_service.list_items(db)
    return [ItemResponse.model_validate(i) for i in items]


@router.get("/{item_id}", response_model=ItemResponse, summary="Get item by ID")
async def get_item(
    item_id: str,
    db: AsyncSession = Depends(get_db),
    _user: TokenPayload = Depends(get_current_user),
) -> ItemResponse:
    item = await item_service.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return ItemResponse.model_validate(item)


@router.post(
    "/",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create item",
)
async def create_item(
    body: ItemCreate,
    db: AsyncSession = Depends(get_db),
    _user: TokenPayload = Depends(get_current_user),
) -> ItemResponse:
    item = await item_service.create_item(db, name=body.name, description=body.description)
    return ItemResponse.model_validate(item)


@router.put("/{item_id}", response_model=ItemResponse, summary="Update item")
async def update_item(
    item_id: str,
    body: ItemUpdate,
    db: AsyncSession = Depends(get_db),
    _user: TokenPayload = Depends(get_current_user),
) -> ItemResponse:
    item = await item_service.update_item(db, item_id, name=body.name, description=body.description)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return ItemResponse.model_validate(item)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete item")
async def delete_item(
    item_id: str,
    db: AsyncSession = Depends(get_db),
    _user: TokenPayload = Depends(get_current_user),
) -> None:
    deleted = await item_service.delete_item(db, item_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
