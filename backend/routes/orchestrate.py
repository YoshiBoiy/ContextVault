"""Orchestration routes"""
from fastapi import APIRouter, HTTPException, Depends, Request
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional, Dict
from ..models.orchestrate import OrchestrateRequest, OrchestrateResponse
from ..services.orchestrator_service import OrchestratorService
from ..services.x402_payment_service import X402PaymentService
from ..services.access_grant_service import AccessGrantService
from ..services.module_registry_service import ModuleRegistryService

router = APIRouter(prefix="/api", tags=["orchestrate"])


from backend.dependencies import get_db


def get_orchestrator_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> OrchestratorService:
    payment_service = X402PaymentService(db)
    grant_service = AccessGrantService(db)
    module_service = ModuleRegistryService(db)
    return OrchestratorService(db, payment_service, grant_service, module_service)


@router.post("/orchestrate", response_model=OrchestrateResponse)
async def orchestrate(
    request: OrchestrateRequest,
    http_request: Request,
    payer: str = "user_123",  # TODO: Extract from auth context
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Run the full orchestration chain (draft → compliance → validator → output)
    
    Payment is handled by x402 middleware before this endpoint is reached.
    The receipt is extracted from headers and validated.
    """
    service = get_orchestrator_service(db)
    
    # Extract headers for receipt validation
    headers_dict = dict(http_request.headers)
    
    try:
        result = await service.orchestrate(
            prompt=request.prompt,
            modules=request.modules,
            payer=payer,
            headers=headers_dict
        )
        
        return OrchestrateResponse(**result)
    except ValueError as e:
        # Receipt validation error
        raise HTTPException(status_code=402, detail=str(e))  # Payment Required
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/usage_events", response_model=dict)
async def get_usage_events(
    module_id: str = None,
    limit: int = 50,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get invocation logs (for demo visualization)"""
    from fastapi import Query
    
    query_filter = {}
    if module_id:
        query_filter["module_id"] = module_id
    
    events = []
    async for event in db.usage_events.find(query_filter).sort("created_at", -1).limit(limit):
        event["_id"] = str(event["_id"])
        if event.get("payment_id"):
            try:
                from bson import ObjectId
                if isinstance(event["payment_id"], ObjectId):
                    event["payment_id"] = str(event["payment_id"])
            except:
                pass
        if event.get("created_at"):
            from datetime import datetime
            if isinstance(event["created_at"], datetime):
                event["created_at"] = event["created_at"].isoformat()
            else:
                event["created_at"] = str(event["created_at"])
        events.append(event)
    
    total = await db.usage_events.count_documents(query_filter)
    
    return {
        "events": events,
        "total": total
    }

