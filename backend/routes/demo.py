"""Demo API routes for hackathon"""
from fastapi import APIRouter, HTTPException, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from backend.dependencies import get_db
from backend.models.memory import (
    MemorySearchQuery,
    MemorySearchResult,
    MemoryUnlockRequest,
    MemoryUnlockResponse,
    MemoryAccessRequest,
    MemoryPackFull,
    GenerateAnswerRequest,
    GenerateAnswerResponse
)
from backend.services.memory_pack_service import MemoryPackService
from backend.services.answer_generator_service import AnswerGeneratorService

router = APIRouter(prefix="/api/demo", tags=["demo"])


def get_memory_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> MemoryPackService:
    return MemoryPackService(db)


def get_answer_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> AnswerGeneratorService:
    return AnswerGeneratorService(db)


@router.post("/search", response_model=MemorySearchResult)
async def search_memories(
    query: MemorySearchQuery,
    memory_service: MemoryPackService = Depends(get_memory_service)
):
    """
    Search for memory packs using vector similarity or text search.
    Returns preview with redacted content.
    """
    try:
        result = await memory_service.vector_search(query.query, query.limit)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.post("/unlock", response_model=MemoryUnlockResponse)
async def unlock_memory(
    request: MemoryUnlockRequest,
    memory_service: MemoryPackService = Depends(get_memory_service)
):
    """
    Unlock a memory pack by creating a payment and access grant.
    Returns grant_id and expires_at for TTL demonstration.
    """
    try:
        result = await memory_service.unlock_memory(
            memory_id=request.memory_id,
            payer=request.payer
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unlock failed: {str(e)}")


@router.get("/memory", response_model=MemoryPackFull)
async def get_memory(
    grant_id: str,
    memory_id: str,
    memory_service: MemoryPackService = Depends(get_memory_service)
):
    """
    Get full memory pack content using a valid grant.
    Grant must be active (not expired).
    """
    try:
        memory = await memory_service.get_memory_full(memory_id, grant_id)
        
        if not memory:
            raise HTTPException(
                status_code=403,
                detail="Access denied. Grant may be expired or invalid."
            )
        
        return memory
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memory: {str(e)}")


@router.post("/generate", response_model=GenerateAnswerResponse)
async def generate_answer(
    request: GenerateAnswerRequest,
    answer_service: AnswerGeneratorService = Depends(get_answer_service),
    memory_service: MemoryPackService = Depends(get_memory_service)
):
    """
    Generate an answer to a question.
    If memory_grant_id is provided, generates improved answer using memory pack.
    Otherwise, generates baseline answer.
    """
    try:
        # Generate baseline if no grant provided
        if not request.memory_grant_id:
            result = await answer_service.generate_baseline_answer(request.question)
            return result
        
        # Extract memory_id from grant (we need to look it up)
        db = memory_service.db
        grant = await db.access_grants.find_one({"grant_id": request.memory_grant_id})
        
        if not grant:
            raise HTTPException(status_code=404, detail="Grant not found")
        
        memory_id = grant["module_id"]  # memory_id stored as module_id
        
        # Get full memory using grant
        memory = await memory_service.get_memory_full(memory_id, request.memory_grant_id)
        
        if not memory:
            raise HTTPException(
                status_code=403,
                detail="Cannot access memory. Grant may be expired or invalid."
            )
        
        # Generate improved answer
        result = await answer_service.generate_improved_answer(request.question, memory)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Answer generation failed: {str(e)}")


@router.get("/grant-status")
async def check_grant_status(
    grant_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """
    Check the status of an access grant (for TTL countdown).
    Returns status, expires_at, and time_remaining_seconds.
    """
    from backend.services.access_grant_service import AccessGrantService
    grant_service = AccessGrantService(db)
    
    status = await grant_service.get_grant_status(grant_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    return status


@router.post("/auto-improve")
async def auto_improve_answer(
    request: GenerateAnswerRequest,
    answer_service: AnswerGeneratorService = Depends(get_answer_service),
    memory_service: MemoryPackService = Depends(get_memory_service)
):
    """
    Automatically find best matching memory pack and generate improved answer.
    Returns both baseline and improved answers with the memory pack used.
    """
    try:
        # Generate baseline answer
        baseline = await answer_service.generate_baseline_answer(request.question)
        
        # Search for best matching memory pack
        search_result = await memory_service.vector_search(request.question, limit=3)
        
        if not search_result["results"]:
            return {
                "baseline": baseline,
                "improved": None,
                "memory_pack_used": None,
                "message": "No relevant memory packs found"
            }
        
        # Get top matching memory pack
        best_match = search_result["results"][0]
        memory_id = best_match["memory_id"]
        
        # Auto-unlock the memory pack
        unlock_result = await memory_service.unlock_memory(
            memory_id=memory_id,
            payer="demo-user"
        )
        
        # Get full memory content
        memory = await memory_service.get_memory_full(memory_id, unlock_result["grant_id"])
        
        if not memory:
            return {
                "baseline": baseline,
                "improved": None,
                "memory_pack_used": best_match,
                "message": "Failed to access memory pack"
            }
        
        # Generate improved answer
        improved = await answer_service.generate_improved_answer(request.question, memory)
        
        return {
            "baseline": baseline,
            "improved": improved,
            "memory_pack_used": {
                "memory_id": best_match["memory_id"],
                "title": best_match["title"],
                "priceUsd": best_match["priceUsd"],
                "confidenceScore": best_match.get("confidenceScore", 0.9),
                "tags": best_match.get("tags", []),
                "score": best_match.get("score", 0)
            },
            "grant_id": unlock_result["grant_id"],
            "payment_id": unlock_result["payment_id"],
            "payment_method": "X402",
            "payment_amount_usd": best_match["priceUsd"],
            "payment_timestamp": unlock_result.get("created_at", datetime.utcnow()).isoformat(),
            "grant_expires_at": unlock_result["expires_at"],
            "all_matches": search_result["results"][:3]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Auto-improve failed: {str(e)}")
