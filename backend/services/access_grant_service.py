"""Access Grant Service for TTL-based grants"""
import os
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()

# Default TTL for grants (2-5 minutes for demo)
GRANT_TTL_MINUTES = int(os.getenv("GRANT_TTL_MINUTES", "2"))


class AccessGrantService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.ttl_minutes = GRANT_TTL_MINUTES
    
    async def create_grant(self, module_id: str, payment_id: str, granted_to: str, max_invocations: int = 1) -> Dict:
        """Create an access grant with TTL"""
        grant_id = f"grant_{secrets.token_hex(12)}"
        expires_at = datetime.utcnow() + timedelta(minutes=self.ttl_minutes)
        
        grant_doc = {
            "grant_id": grant_id,
            "module_id": module_id,
            "payment_id": ObjectId(payment_id) if isinstance(payment_id, str) and len(payment_id) == 24 else payment_id,
            "granted_to": granted_to,
            "expires_at": expires_at,
            "status": "active",
            "metadata": {
                "max_invocations": max_invocations,
                "invocations_used": 0
            },
            "created_at": datetime.utcnow()
        }
        
        result = await self.db.access_grants.insert_one(grant_doc)
        grant_doc["_id"] = str(result.inserted_id)
        grant_doc["payment_id"] = str(grant_doc["payment_id"])
        
        return grant_doc
    
    async def validate_grant(self, grant_id: str, module_id: str, granted_to: str) -> tuple[bool, Optional[Dict]]:
        """Validate a grant is active and can be used"""
        grant = await self.db.access_grants.find_one({"grant_id": grant_id})
        
        if not grant:
            return False, {"error": "Grant not found"}
        
        # Check expiration
        now = datetime.utcnow()
        if grant["expires_at"] < now:
            # Update status
            await self.db.access_grants.update_one(
                {"grant_id": grant_id},
                {"$set": {"status": "expired"}}
            )
            return False, {"error": "Grant expired", "expires_at": grant["expires_at"].isoformat()}
        
        # Check status
        if grant["status"] != "active":
            return False, {"error": f"Grant status: {grant['status']}"}
        
        # Check module_id matches
        if grant["module_id"] != module_id:
            return False, {"error": "Grant not valid for this module"}
        
        # Check granted_to matches (or is a module paying forward)
        if grant["granted_to"] != granted_to and not granted_to.startswith("module:"):
            return False, {"error": "Grant not valid for this entity"}
        
        # Check invocations limit
        if grant["metadata"]["invocations_used"] >= grant["metadata"]["max_invocations"]:
            return False, {"error": "Grant invocation limit reached"}
        
        return True, grant
    
    async def use_grant(self, grant_id: str) -> bool:
        """Increment invocation count for a grant"""
        result = await self.db.access_grants.update_one(
            {"grant_id": grant_id},
            {"$inc": {"metadata.invocations_used": 1}}
        )
        return result.modified_count > 0
    
    async def get_grant_status(self, grant_id: str) -> Optional[Dict]:
        """Get grant status and remaining TTL"""
        grant = await self.db.access_grants.find_one({"grant_id": grant_id})
        
        if not grant:
            return None
        
        now = datetime.utcnow()
        expires_at = grant["expires_at"]
        
        if expires_at < now:
            status = "expired"
            time_remaining = 0
        else:
            status = grant["status"]
            time_remaining = int((expires_at - now).total_seconds())
        
        return {
            "grant_id": grant_id,
            "status": status,
            "expires_at": expires_at.isoformat(),
            "time_remaining_seconds": time_remaining if time_remaining > 0 else None
        }

