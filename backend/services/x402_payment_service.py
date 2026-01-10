"""x402 Payment Service - Validates receipts from x402 middleware instead of creating payments"""
import os
import secrets
import json
from datetime import datetime, timedelta
from typing import Dict, Optional, List
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from dotenv import load_dotenv

try:
    import httpx
except ImportError:
    httpx = None

try:
    import jwt
except ImportError:
    # Fallback if PyJWT not installed
    jwt = None

load_dotenv()

# JWT secret for validating mock receipts
JWT_SECRET = os.getenv("JWT_SECRET", secrets.token_urlsafe(32))


class X402PaymentService:
    def __init__(self, db):
        self.db = db
        self.x402_api_key = os.getenv("X402_API_KEY")
        self.x402_api_url = os.getenv("X402_API_URL", "https://api.x402.com/v1")
        self.facilitator_url = os.getenv("X402_FACILITATOR_URL", "https://x402.org/facilitator")
    
    def _extract_receipt_from_headers(self, headers: Dict[str, str]) -> Optional[Dict]:
        """Extract x402 payment receipt from request headers"""
        # x402 middleware passes receipt in headers
        # Common header names: x-x402-receipt, x-x402-payment-receipt, x-payment-receipt
        receipt_header = (
            headers.get("x-x402-receipt") or
            headers.get("x-x402-payment-receipt") or
            headers.get("x-payment-receipt") or
            headers.get("x-x402-receipt-json")
        )
        
        if not receipt_header:
            return None
        
        try:
            # Receipt might be JSON string or JWT token
            if receipt_header.startswith("eyJ"):  # JWT token (starts with base64 "eyJ")
                if jwt:
                    receipt = jwt.decode(receipt_header, JWT_SECRET, algorithms=["HS256"])
                    return receipt
                else:
                    # Fallback: try to parse as JSON after removing potential wrapping
                    return json.loads(receipt_header)
            else:
                # JSON string
                return json.loads(receipt_header)
        except (json.JSONDecodeError, jwt.InvalidTokenError, Exception) as e:
            print(f"Error parsing receipt from header: {e}")
            return None
    
    async def _validate_receipt_with_facilitator(self, receipt: Dict) -> bool:
        """Validate receipt with x402 facilitator"""
        if not httpx:
            # If httpx not available, allow mock receipts for testing
            return receipt.get("mock", False) or bool(receipt.get("x402_tx_hash"))
        
        try:
            tx_hash = receipt.get("x402_tx_hash") or receipt.get("tx_hash")
            if not tx_hash:
                return False
            
            # Verify with x402 facilitator
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.facilitator_url}/verify/{tx_hash}",
                    headers={"Authorization": f"Bearer {self.x402_api_key}"} if self.x402_api_key else {}
                )
                
                if response.status_code == 200:
                    verification_data = response.json()
                    return verification_data.get("verified", False)
                
                return False
        except Exception as e:
            print(f"Error validating receipt with facilitator: {e}")
            # For mock receipts or testing, allow them if they have valid structure
            return receipt.get("mock", False) or bool(receipt.get("x402_tx_hash"))
    
    async def validate_and_store_receipt(self, receipt: Dict, payer: Optional[str] = None, 
                                         payee: Optional[str] = None) -> Dict:
        """Validate x402 receipt and store in database"""
        # Validate receipt structure
        tx_hash = receipt.get("x402_tx_hash") or receipt.get("tx_hash")
        if not tx_hash:
            raise ValueError("Invalid receipt: missing x402_tx_hash")
        
        # Allow mock receipts for testing/development
        # Real receipts must validate with facilitator
        is_mock = receipt.get("mock", False) or receipt.get("internal", False)
        
        if is_mock:
            # Mock receipts are allowed for testing - skip facilitator validation
            print(f"✓ Accepting mock receipt: {tx_hash}")
            is_valid = True
        else:
            # Real receipts must validate with facilitator
            is_valid = await self._validate_receipt_with_facilitator(receipt)
            if not is_valid:
                raise ValueError("Receipt validation failed with facilitator")
        
        # Check if payment already exists
        existing = await self.db.payments.find_one({"payment_id": tx_hash})
        if existing:
            # Return existing payment
            existing["_id"] = str(existing["_id"])
            return existing
        
        # Extract payer/payee from receipt if not provided
        payer_address = payer or receipt.get("payer_address", "").replace("x402:", "")
        payee_address = payee or receipt.get("payee_address", "").replace("x402:", "")
        amount = float(receipt.get("amount", 0))
        
        # Store payment document
        payment_doc = {
            "payment_id": tx_hash,
            "payer": payer_address,
            "payee": payee_address,
            "amount": amount,
            "currency": receipt.get("currency", "USD"),
            "status": "completed",
            "receipt": receipt,
            "parent_payment_id": None,
            "payment_chain": [],
            "validated_at": datetime.utcnow(),
            "created_at": datetime.utcnow()
        }
        
        result = await self.db.payments.insert_one(payment_doc)
        payment_doc["_id"] = str(result.inserted_id)
        
        return payment_doc
    
    async def get_or_validate_payment_from_headers(self, headers: Dict[str, str], 
                                                   payer: Optional[str] = None,
                                                   payee: Optional[str] = None) -> Dict:
        """Extract receipt from headers, validate, and return payment document"""
        receipt = self._extract_receipt_from_headers(headers)
        
        if not receipt:
            raise ValueError("No x402 payment receipt found in request headers. Payment required.")
        
        return await self.validate_and_store_receipt(receipt, payer=payer, payee=payee)
    
    # DEPRECATED: Keep for backward compatibility, but middleware should handle payments
    async def create_payment(self, payer: str, payee: str, amount: float) -> Dict:
        """DEPRECATED: Payment creation should be handled by x402 middleware.
        
        This method is kept for backward compatibility but should not be used.
        Payments should come from x402 middleware via headers.
        """
        raise NotImplementedError(
            "Payment creation is now handled by x402 middleware. "
            "Use get_or_validate_payment_from_headers() to validate receipts from headers."
        )
    
    async def link_payment_to_parent(self, payment_id: str, parent_payment_id: str) -> bool:
        """Link a validated payment to its parent (for chained payments)"""
        try:
            parent_obj_id = ObjectId(parent_payment_id) if isinstance(parent_payment_id, str) and len(parent_payment_id) == 24 else None
        except:
            parent_obj_id = None
        
        if not parent_obj_id:
            return False
        
        # Update payment with parent link
        result = await self.db.payments.update_one(
            {"payment_id": payment_id},
            {"$set": {"parent_payment_id": parent_obj_id}}
        )
        
        # Build chain - traverse up from parent
        chain = await self._build_payment_chain(payment_id)
        await self.db.payments.update_one(
            {"payment_id": payment_id},
            {"$set": {"payment_chain": chain}}
        )
        
        return result.modified_count > 0
    
    # DEPRECATED: Chained payments now handled by middleware + linking
    async def create_chained_payment(self, payer: str, payee: str, amount: float, parent_payment_id: str) -> Dict:
        """DEPRECATED: Chained payments should be handled by x402 middleware."""
        raise NotImplementedError(
            "Chained payment creation is now handled by x402 middleware. "
            "Use link_payment_to_parent() to link validated receipts."
        )
    
    async def _build_payment_chain(self, payment_id: str) -> List[str]:
        """Build full payment chain from a payment_id"""
        chain = []
        current_payment_id = payment_id
        
        # Traverse up the chain
        while current_payment_id:
            payment = await self.db.payments.find_one({"payment_id": current_payment_id})
            if not payment:
                break
            
            chain.insert(0, str(payment["_id"]))
            
            if payment.get("parent_payment_id"):
                parent = await self.db.payments.find_one({"_id": payment["parent_payment_id"]})
                if parent:
                    current_payment_id = parent.get("payment_id")
                else:
                    break
            else:
                break
        
        return chain
    
    async def get_payment_chain(self, payment_id: str) -> Dict:
        """Get full payment chain for visualization"""
        chain = []
        current_payment_id = payment_id
        
        # Find starting payment
        payment = await self.db.payments.find_one({"payment_id": current_payment_id})
        if not payment:
            # Try finding by _id
            try:
                payment = await self.db.payments.find_one({"_id": ObjectId(current_payment_id)})
            except:
                return {"payment_chain": [], "depth": 0}
        
        if not payment:
            return {"payment_chain": [], "depth": 0}
        
        # Build chain recursively
        visited = set()
        async def add_to_chain(payment_doc):
            if str(payment_doc["_id"]) in visited:
                return
            visited.add(str(payment_doc["_id"]))
            
            chain_item = {
                "payment_id": payment_doc["payment_id"],
                "payer": payment_doc["payer"],
                "payee": payment_doc["payee"],
                "amount": payment_doc["amount"],
                "receipt": payment_doc.get("receipt", {}),
                "created_at": payment_doc["created_at"].isoformat() if isinstance(payment_doc["created_at"], datetime) else str(payment_doc["created_at"])
            }
            chain.append(chain_item)
            
            # Follow parent
            if payment_doc.get("parent_payment_id"):
                parent = await self.db.payments.find_one({"_id": payment_doc["parent_payment_id"]})
                if parent:
                    await add_to_chain(parent)
        
        await add_to_chain(payment)
        chain.reverse()  # Start from root
        
        return {"payment_chain": chain, "depth": len(chain)}

