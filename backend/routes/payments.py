"""Payment and access grant routes - Updated to validate x402 receipts from middleware"""
from fastapi import APIRouter, HTTPException, Depends, Request, Header
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import Optional
from ..models.payment import PaymentCreate, PaymentResponse, QuoteRequest, QuoteResponse, PaymentChainResponse
from ..models.grant import GrantResponse, GrantStatusResponse
from ..services.x402_payment_service import X402PaymentService
from ..services.access_grant_service import AccessGrantService
from ..services.module_registry_service import ModuleRegistryService

router = APIRouter(prefix="/api", tags=["payments"])


from backend.dependencies import get_db, get_x402_receipt_from_headers


def get_payment_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> X402PaymentService:
    return X402PaymentService(db)


def get_grant_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> AccessGrantService:
    return AccessGrantService(db)


def get_module_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> ModuleRegistryService:
    return ModuleRegistryService(db)


@router.post("/quote", response_model=QuoteResponse)
async def get_quote(
    quote_request: QuoteRequest,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get price quote for invoking a module"""
    import secrets
    from datetime import datetime
    
    service = get_module_service(db)
    module = await service.get_module(quote_request.module_id)
    
    if not module:
        raise HTTPException(status_code=404, detail=f"Module {quote_request.module_id} not found")
    
    quote_id = f"quote_{secrets.token_hex(8)}"
    
    return QuoteResponse(
        module_id=quote_request.module_id,
        price=module["price_per_call"] * quote_request.invocations,
        currency="USD",
        quote_id=quote_id
    )


@router.post("/pay", response_model=dict)
async def validate_payment_and_create_grant(
    payment_data: PaymentCreate,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Validate x402 payment receipt from middleware and create access grant
    
    Note: Payment is now handled by x402 middleware before this endpoint is reached.
    This endpoint validates the receipt and creates a grant for module access.
    """
    payment_service = get_payment_service(db)
    grant_service = get_grant_service(db)
    module_service = get_module_service(db)
    
    # Get module
    module = await module_service.get_module(payment_data.module_id)
    if not module:
        raise HTTPException(status_code=404, detail=f"Module {payment_data.module_id} not found")
    
    # Extract and validate x402 receipt from headers (set by middleware)
    try:
        headers_dict = dict(request.headers)
        payment = await payment_service.get_or_validate_payment_from_headers(
            headers=headers_dict,
            payer=payment_data.payer,
            payee=f"module:{payment_data.module_id}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=402,  # Payment Required
            detail=str(e) or "x402 payment receipt required. Payment should be handled by middleware."
        )
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid payment receipt: {str(e)}"
        )
    
    # Verify payment amount matches module price
    if abs(payment["amount"] - module["price_per_call"]) > 0.001:  # Allow small floating point differences
        raise HTTPException(
            status_code=400,
            detail=f"Payment amount mismatch. Expected ${module['price_per_call']:.2f}, got ${payment['amount']:.2f}"
        )
    
    # Create grant linked to validated payment
    grant = await grant_service.create_grant(
        module_id=payment_data.module_id,
        payment_id=payment["_id"],
        granted_to=payment_data.payer
    )
    
    return {
        "payment_id": payment["payment_id"],
        "grant_id": grant["grant_id"],
        "expires_at": grant["expires_at"].isoformat() if hasattr(grant["expires_at"], "isoformat") else str(grant["expires_at"]),
        "receipt": payment["receipt"]
    }


@router.get("/payments/{payment_id}/chain", response_model=PaymentChainResponse)
async def get_payment_chain(
    payment_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get full payment chain for a transaction"""
    payment_service = get_payment_service(db)
    chain_data = await payment_service.get_payment_chain(payment_id)
    return PaymentChainResponse(**chain_data)


@router.get("/grants/{grant_id}/status", response_model=GrantStatusResponse)
async def get_grant_status(
    grant_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Check grant validity and remaining TTL"""
    grant_service = get_grant_service(db)
    status = await grant_service.get_grant_status(grant_id)
    
    if not status:
        raise HTTPException(status_code=404, detail=f"Grant {grant_id} not found")
    
    return GrantStatusResponse(**status)

