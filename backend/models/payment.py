"""Payment Pydantic models"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class Receipt(BaseModel):
    x402_tx_hash: str
    timestamp: datetime
    payer_address: str
    payee_address: str
    amount: str
    currency: str = "USD"
    network: str
    verification_url: Optional[str] = None
    signed_receipt: Optional[str] = None  # JWT for mock receipts
    mock: bool = False


class PaymentCreate(BaseModel):
    module_id: str = Field(..., description="Module to pay for")
    payer: Optional[str] = Field(default="user_123", description="Payer identifier (user_123 or module:module_id)")
    quote_id: Optional[str] = None


class PaymentResponse(BaseModel):
    payment_id: str
    payer: str
    payee: str
    amount: float
    currency: str
    status: str
    receipt: Receipt
    parent_payment_id: Optional[str] = None
    payment_chain: List[str] = Field(default_factory=list)
    created_at: datetime

    class Config:
        from_attributes = True


class QuoteRequest(BaseModel):
    module_id: str = Field(..., description="Module identifier")
    invocations: int = Field(default=1, ge=1, description="Number of invocations")


class QuoteResponse(BaseModel):
    module_id: str
    price: float
    currency: str = "USD"
    quote_id: str


class PaymentChainResponse(BaseModel):
    payment_chain: List[Dict[str, Any]]
    depth: int

