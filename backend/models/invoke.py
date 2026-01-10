"""Invocation Pydantic models"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class InvokeRequest(BaseModel):
    module_id: str = Field(..., description="Module identifier")
    grant_id: str = Field(..., description="Access grant ID")
    input: str = Field(..., description="Input prompt/text")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class InvokeResponse(BaseModel):
    output: Optional[str] = None
    status: str  # success | blocked | error
    block_reason: Optional[str] = None
    suggested_rewrite: Optional[str] = None
    execution_time_ms: int
    event_id: Optional[str] = None

