"""Orchestration Pydantic models"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class OrchestrationStage(BaseModel):
    module: str
    output: Optional[str] = None
    payment_id: Optional[str] = None
    status: str  # success | blocked | error
    block_reason: Optional[str] = None
    suggested_rewrite: Optional[str] = None
    execution_time_ms: Optional[int] = None


class OrchestrateRequest(BaseModel):
    prompt: str = Field(..., description="User prompt")
    modules: List[str] = Field(default=[], description="List of module IDs to use in orchestration")


class OrchestrateResponse(BaseModel):
    orchestration_id: str
    draft: str
    stages: List[OrchestrationStage]
    final_output: str
    payment_chain: List[str]
    total_cost: float
    execution_time_ms: int

