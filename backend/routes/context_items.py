"""Context items routes with vector search"""
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel
from ..services.context_service import ContextService

router = APIRouter(prefix="/api/context-items", tags=["context-items"])


from backend.dependencies import get_db


def get_context_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> ContextService:
    return ContextService(db)


class ContextSearchQuery(BaseModel):
    query: str
    limit: int = 10
    pack_id: Optional[str] = None
    space: Optional[str] = None
    type: Optional[str] = None


@router.get("", response_model=dict)
async def list_context_items(
    pack_id: Optional[str] = Query(None),
    space: Optional[str] = Query(None),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """List context items, optionally filtered by pack_id or space"""
    service = get_context_service(db)
    result = await service.list_items(pack_id=pack_id, space=space, limit=limit)
    return result


@router.post("/search", response_model=dict)
async def search_context_items(
    search_query: ContextSearchQuery,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Vector search for context items using Atlas Vector Search"""
    service = get_context_service(db)
    result = await service.search_items(
        query=search_query.query,
        limit=search_query.limit,
        pack_id=search_query.pack_id,
        space=search_query.space,
        item_type=search_query.type
    )
    return result


@router.get("/{item_id}", response_model=dict)
async def get_context_item(item_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Get a specific context item by ID"""
    service = get_context_service(db)
    item = await service.get_item(item_id)
    
    if not item:
        raise HTTPException(status_code=404, detail=f"Context item {item_id} not found")
    
    return item

