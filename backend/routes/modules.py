"""Module management routes"""
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..models.module import ModuleCreate, ModuleResponse, ModuleSearchQuery, ModuleSearchResult
from ..services.module_registry_service import ModuleRegistryService

router = APIRouter(prefix="/api/modules", tags=["modules"])


from backend.dependencies import get_db


def get_module_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> ModuleRegistryService:
    return ModuleRegistryService(db)


@router.post("", response_model=dict)
async def create_module(
    module_data: ModuleCreate,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Create/register a new context module"""
    service = get_module_service(db)
    
    # Check if module_id already exists
    existing = await service.get_module(module_data.module_id)
    if existing:
        raise HTTPException(status_code=400, detail=f"Module {module_data.module_id} already exists")
    
    module = await service.create_module(module_data.dict())
    
    return {
        "module_id": module["module_id"],
        "status": "registered",
        "embedding_generated": True
    }


@router.get("", response_model=dict)
async def list_modules(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    category: Optional[str] = None,
    sort: str = Query(default="rating", pattern="^(rating|price|recency)$"),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """List all active modules (paginated)"""
    service = get_module_service(db)
    result = await service.list_modules(page=page, limit=limit, category=category, sort=sort)
    return result


@router.get("/{module_id}", response_model=ModuleResponse)
async def get_module(module_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Get module details"""
    service = get_module_service(db)
    module = await service.get_module(module_id)
    
    if not module:
        raise HTTPException(status_code=404, detail=f"Module {module_id} not found")
    
    # Convert ObjectId to string
    if "_id" in module:
        module["_id"] = str(module["_id"])
    
    return module


@router.post("/search", response_model=dict)
async def search_modules(
    query: ModuleSearchQuery,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Vector search for modules"""
    service = get_module_service(db)
    result = await service.vector_search(query.query, query.limit)
    return result

