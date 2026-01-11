"""Access Grant Pydantic models"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class GrantMetadata(BaseModel):
    max_invocations: int = Field(default=1, ge=1)
    invocations_used: int = Field(default=0, ge=0)


class GrantResponse(BaseModel):
    grant_id: str
    module_id: str
    payment_id: str
    granted_to: str
    expires_at: datetime
    status: str  # active | expired | revoked
    metadata: GrantMetadata
    created_at: datetime

    class Config:
        from_attributes = True


class GrantStatusResponse(BaseModel):
    grant_id: str
    status: str  # active | expired
    expires_at: datetime
    time_remaining_seconds: Optional[int] = None

