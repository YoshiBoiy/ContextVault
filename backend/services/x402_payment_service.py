"""x402 Payment Service with real API support and mock fallback"""
import os
import secrets
from datetime import datetime, timedelta
from typing import Dict, Optional, List
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from dotenv import load_dotenv

try:
    import jwt
except ImportError:
    # Fallback if PyJWT not installed
    jwt = None

load_dotenv()

# JWT secret for signing mock receipts
JWT_SECRET = os.getenv("JWT_SECRET", secrets.token_urlsafe(32))


class X402PaymentService:
    def __init__(self, db):
        self.db = db
        self.x402_api_key = os.getenv("X402_API_KEY")
        self.x402_api_url = os.getenv("X402_API_URL", "https://api.x402.com/v1")
    
    async def _x402_api_create_payment(self, payer: str, payee: str, amount: float) -> Dict:
        """Try to create payment via real x402 API"""
        # TODO: Implement real x402 API call if API key is available
        # For now, this will always raise to trigger fallback
        if not self.x402_api_key:
            raise ValueError("X402 API key not configured")
        
        # Example implementation (would use requests or httpx):
        # import httpx
        # async with httpx.AsyncClient() as client:
        #     response = await client.post(
        #         f"{self.x402_api_url}/payments",
        #         headers={"Authorization": f"Bearer {self.x402_api_key}"},
        #         json={"payer": payer, "payee": payee, "amount": amount}
        #     )
        #     return response.json()
        
        raise NotImplementedError("Real x402 API not implemented, using mock")
    
    def _generate_mock_receipt(self, payer: str, payee: str, amount: float) -> Dict:
        """Generate a signed mock receipt"""
        tx_hash = "mock_0x" + secrets.token_hex(16)
        timestamp = datetime.utcnow()
        
        # Create receipt payload
        receipt_data = {
            "x402_tx_hash": tx_hash,
            "timestamp": timestamp.isoformat() + "Z",
            "payer_address": f"x402:{payer}",
            "payee_address": f"x402:{payee}",
            "amount": str(amount),
            "currency": "USD",
            "network": "x402-testnet",
            "mock": True
        }
        
        # Sign receipt with JWT if available
        if jwt:
            signed_receipt = jwt.encode(receipt_data, JWT_SECRET, algorithm="HS256")
            receipt_data["signed_receipt"] = signed_receipt
        else:
            # Simple signature if JWT not available
            import hashlib
            signature = hashlib.sha256(f"{tx_hash}{timestamp}".encode()).hexdigest()
            receipt_data["signed_receipt"] = signature
        
        return receipt_data
    
    async def create_payment(self, payer: str, payee: str, amount: float) -> Dict:
        """Create payment and return receipt (real or mock)"""
        # Try real x402 API first
        try:
            receipt = await self._x402_api_create_payment(payer, payee, amount)
        except (ValueError, NotImplementedError, Exception) as e:
            # Fallback to mock
            print(f"x402 API unavailable, using mock receipt: {e}")
            receipt = self._generate_mock_receipt(payer, payee, amount)
        
        # Store in MongoDB
        payment_doc = {
            "payment_id": receipt["x402_tx_hash"],
            "payer": payer,
            "payee": payee,
            "amount": amount,
            "currency": "USD",
            "status": "completed",
            "receipt": receipt,
            "parent_payment_id": None,
            "payment_chain": [],
            "created_at": datetime.utcnow()
        }
        
        result = await self.db.payments.insert_one(payment_doc)
        payment_doc["_id"] = str(result.inserted_id)
        
        return payment_doc
    
    async def create_chained_payment(self, payer: str, payee: str, amount: float, parent_payment_id: str) -> Dict:
        """Create chained payment (module A pays module B)"""
        receipt = await self.create_payment(payer, payee, amount)
        
        # Link to parent - parent_payment_id should be the _id (ObjectId) of the parent payment
        try:
            parent_obj_id = ObjectId(parent_payment_id) if isinstance(parent_payment_id, str) and len(parent_payment_id) == 24 else None
        except:
            parent_obj_id = None
        
        if parent_obj_id:
            await self.db.payments.update_one(
                {"payment_id": receipt["payment_id"]},
                {"$set": {"parent_payment_id": parent_obj_id}}
            )
        
        # Build chain - traverse up from parent
        chain = await self._build_payment_chain(receipt["payment_id"])
        await self.db.payments.update_one(
            {"payment_id": receipt["payment_id"]},
            {"$set": {"payment_chain": chain}}
        )
        
        receipt["parent_payment_id"] = parent_payment_id
        receipt["payment_chain"] = chain
        
        return receipt
    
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

