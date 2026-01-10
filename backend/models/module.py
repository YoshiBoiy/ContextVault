"""Module Pydantic models"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class QualitySignals(BaseModel):
    avg_rating: float = Field(default=0.0, ge=0.0, le=5.0)
    total_uses: int = Field(default=0, ge=0)
    success_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    last_updated: Optional[datetime] = None


class ModuleCreate(BaseModel):
    module_id: str = Field(..., description="Unique module identifier")
    name: str = Field(..., description="Module name")
    description: str = Field(..., description="Module description")
    endpoint: str = Field(..., description="HTTP endpoint URL")
    price_per_call: float = Field(..., gt=0, description="Price in USD")
    provider: str = Field(..., description="Module owner/provider")
    category: str = Field(..., description="Module category")
    tags: List[str] = Field(default_factory=list, description="Module tags")


class ModuleResponse(BaseModel):
    _id: Optional[str] = None
    module_id: str
    name: str
    description: str
    endpoint: str
    price_per_call: float
    provider: str
    category: str
    tags: List[str]
    embedding: Optional[List[float]] = None
    quality_signals: QualitySignals
    status: str = "active"
    version: int = 1
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ModuleSearchQuery(BaseModel):
    query: str = Field(..., description="Search query text")
    limit: int = Field(default=10, ge=1, le=100)


class ModuleSearchResult(BaseModel):
    module_id: str
    name: str
    description: str
    score: float
    price_per_call: float
    quality_signals: QualitySignals

