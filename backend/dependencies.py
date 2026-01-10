"""FastAPI dependencies for ContextVault"""
from typing import Optional, Dict
from fastapi import Request, Header, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase

# Global database instance
_db: Optional[AsyncIOMotorDatabase] = None


def set_db(db: AsyncIOMotorDatabase):
    """Set the global database instance"""
    global _db
    _db = db


def get_db() -> AsyncIOMotorDatabase:
    """Get the database instance"""
    if _db is None:
        raise RuntimeError("Database not initialized. Call set_db() first.")
    return _db


async def get_x402_receipt_from_headers(request: Request) -> Dict[str, str]:
    """Extract headers for x402 receipt validation"""
    return dict(request.headers)
