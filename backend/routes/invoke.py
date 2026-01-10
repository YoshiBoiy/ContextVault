"""Module invocation routes"""
from fastapi import APIRouter, HTTPException, Depends, Request
from motor.motor_asyncio import AsyncIOMotorDatabase
import time
import secrets
from datetime import datetime
from ..models.invoke import InvokeRequest, InvokeResponse
from ..services.access_grant_service import AccessGrantService
from ..services.module_registry_service import ModuleRegistryService

router = APIRouter(prefix="/api", tags=["invoke"])


from backend.dependencies import get_db


def get_grant_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> AccessGrantService:
    return AccessGrantService(db)


def get_module_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> ModuleRegistryService:
    return ModuleRegistryService(db)


@router.post("/invoke", response_model=InvokeResponse)
async def invoke_module(
    invoke_request: InvokeRequest,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Invoke a module with an access grant"""
    grant_service = get_grant_service(db)
    module_service = get_module_service(db)
    
    # Validate grant
    is_valid, grant_data = await grant_service.validate_grant(
        grant_id=invoke_request.grant_id,
        module_id=invoke_request.module_id,
        granted_to="user_123"  # TODO: Extract from auth context
    )
    
    if not is_valid:
        raise HTTPException(status_code=403, detail=grant_data.get("error", "Grant validation failed"))
    
    # Get module
    module = await module_service.get_module(invoke_request.module_id)
    if not module:
        raise HTTPException(status_code=404, detail=f"Module {invoke_request.module_id} not found")
    
    start_time = time.time()
    event_id = f"evt_{secrets.token_hex(8)}"
    
    # Make HTTP call to module service
    try:
        import httpx
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                module["endpoint"],
                json={
                    "input": invoke_request.input,
                    "grant_id": invoke_request.grant_id,
                    "context": invoke_request.metadata
                },
                headers={"Content-Type": "application/json"}
            )
            
            execution_time_ms = int((time.time() - start_time) * 1000)
            
            if response.status_code == 200:
                result = response.json()
                
                # Use grant
                await grant_service.use_grant(invoke_request.grant_id)
                
                # Broadcast usage to swarm for live feedback
                try:
                    import json
                    manager = getattr(request.app.state, "manager", None)
                    if manager:
                        signal = {
                            "type": "USAGE_HEARTBEAT",
                            "module_id": invoke_request.module_id,
                            "execution_time_ms": execution_time_ms,
                            "data": {
                                "name": module.get("name", invoke_request.module_id),
                                "status": "active",
                                "timestamp": time.time()
                            }
                        }
                        await manager.broadcast(json.dumps(signal))
                except Exception as e:
                    print(f"Usage broadcast failed: {e}")
                
                # Log usage event
                grant = grant_data
                payment_id = str(grant.get("payment_id", ""))
                await _log_usage_event(
                    db=db,
                    module_id=invoke_request.module_id,
                    grant_id=invoke_request.grant_id,
                    payment_id=payment_id,
                    invoked_by="user_123",
                    input_text=invoke_request.input,
                    output=result.get("output", ""),
                    status=result.get("status", "success"),
                    block_reason=result.get("block_reason"),
                    suggested_rewrite=result.get("suggested_rewrite"),
                    execution_time_ms=execution_time_ms
                )
                
                # Update quality signals
                success = result.get("status") == "success"
                await module_service.update_quality_signals(invoke_request.module_id, success)
                
                return InvokeResponse(
                    output=result.get("output"),
                    status=result.get("status", "success"),
                    block_reason=result.get("block_reason"),
                    suggested_rewrite=result.get("suggested_rewrite"),
                    execution_time_ms=execution_time_ms,
                    event_id=event_id
                )
            else:
                return InvokeResponse(
                    output=None,
                    status="error",
                    block_reason=f"Module returned status {response.status_code}",
                    execution_time_ms=execution_time_ms,
                    event_id=event_id
                )
    except Exception as e:
        execution_time_ms = int((time.time() - start_time) * 1000)
        return InvokeResponse(
            output=None,
            status="error",
            block_reason=str(e),
            execution_time_ms=execution_time_ms,
            event_id=event_id
        )


async def _log_usage_event(db: AsyncIOMotorDatabase, module_id: str, grant_id: str,
                          payment_id: str, invoked_by: str, input_text: str,
                          output: str, status: str, block_reason: str, suggested_rewrite: str,
                          execution_time_ms: int):
    """Log usage event to MongoDB"""
    event_id = f"evt_{secrets.token_hex(8)}"
    
    # Get payment chain
    payment_chain = []
    if payment_id:
        try:
            from bson import ObjectId
            payment = await db.payments.find_one({"_id": ObjectId(payment_id)})
            if payment:
                payment_chain = [str(p) for p in payment.get("payment_chain", [])]
        except:
            pass
    
    event_doc = {
        "event_id": event_id,
        "module_id": module_id,
        "grant_id": grant_id,
        "payment_id": payment_id,
        "invoked_by": invoked_by,
        "input_prompt": input_text[:500],
        "output": output[:1000] if output else None,
        "status": status,
        "block_reason": block_reason,
        "suggested_rewrite": suggested_rewrite,
        "execution_time_ms": execution_time_ms,
        "payment_chain": payment_chain,
        "created_at": datetime.utcnow()
    }
    
    await db.usage_events.insert_one(event_doc)

