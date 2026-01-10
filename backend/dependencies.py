"""Dependency injection for FastAPI routes"""
from motor.motor_asyncio import AsyncIOMotorDatabase

# This will be set during app initialization
_db: AsyncIOMotorDatabase = None

def set_db(db: AsyncIOMotorDatabase):
    """Set the database instance"""
    global _db
    _db = db

def get_db() -> AsyncIOMotorDatabase:
    """Get the database instance"""
    if _db is None:
        raise RuntimeError("Database not initialized. Call set_db() first.")
    return _db

