"""Context packs routes"""
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

router = APIRouter(prefix="/api/context-packs", tags=["context-packs"])


from backend.dependencies import get_db
from backend.services.context_service import ContextService


def get_context_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> ContextService:
    return ContextService(db)


@router.get("", response_model=dict)
async def list_context_packs(
    space: Optional[str] = Query(None),
    limit: int = Query(default=100, ge=1, le=1000),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """List context packs from MongoDB, optionally filtered by space"""
    service = get_context_service(db)
    result = await service.list_packs(space=space, limit=limit)
    return result


@router.get("/{pack_id}", response_model=dict)
async def get_context_pack(pack_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Get a specific context pack by ID"""
    service = get_context_service(db)
    pack = await service.get_pack(pack_id)
    
    if not pack:
        raise HTTPException(status_code=404, detail=f"Context pack {pack_id} not found")
    
    return pack

