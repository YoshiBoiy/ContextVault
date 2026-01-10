"""Payment and access grant routes"""
from fastapi import APIRouter, HTTPException, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from ..models.payment import PaymentCreate, PaymentResponse, QuoteRequest, QuoteResponse, PaymentChainResponse
from ..models.grant import GrantResponse, GrantStatusResponse
from ..services.x402_payment_service import X402PaymentService
from ..services.access_grant_service import AccessGrantService
from ..services.module_registry_service import ModuleRegistryService

router = APIRouter(prefix="/api", tags=["payments"])


from backend.dependencies import get_db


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
async def create_payment(
    payment_data: PaymentCreate,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Initiate x402 payment and receive access grant"""
    payment_service = get_payment_service(db)
    grant_service = get_grant_service(db)
    module_service = get_module_service(db)
    
    # Get module
    module = await module_service.get_module(payment_data.module_id)
    if not module:
        raise HTTPException(status_code=404, detail=f"Module {payment_data.module_id} not found")
    
    # Create payment
    payee = f"module:{payment_data.module_id}"
    payment = await payment_service.create_payment(
        payer=payment_data.payer,
        payee=payee,
        amount=module["price_per_call"]
    )
    
    # Create grant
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

