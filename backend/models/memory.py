"""Memory Pack Pydantic models for hackathon demo"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime


class MemoryFullContent(BaseModel):
    """Full content structure for unlocked memory packs"""
    summary: str
    facts: List[str]
    doNotRules: List[str]
    approvedPhrases: List[str]
    sources: List[str]


class MemoryPackCreate(BaseModel):
    """Create a new memory pack"""
    title: str
    tags: List[str]
    priceUsd: float = Field(gt=0)
    confidenceScore: float = Field(ge=0, le=1, default=0.9)
    previewRedacted: str
    fullContent: MemoryFullContent


class MemoryPackPreview(BaseModel):
    """Memory pack preview (without full content)"""
    memory_id: str
    title: str
    tags: List[str]
    priceUsd: float
    confidenceScore: float
    previewRedacted: str
    lastUpdated: datetime
    score: Optional[float] = None  # Search relevance score


class MemoryPackFull(BaseModel):
    """Full memory pack with content (after unlock)"""
    memory_id: str
    title: str
    tags: List[str]
    priceUsd: float
    confidenceScore: float
    fullContent: MemoryFullContent
    lastUpdated: datetime


class MemorySearchQuery(BaseModel):
    """Search query for memory packs"""
    query: str
    limit: int = Field(default=10, ge=1, le=50)


class MemorySearchResult(BaseModel):
    """Search results with previews"""
    results: List[MemoryPackPreview]
    total: int
    query: str


class MemoryUnlockRequest(BaseModel):
    """Request to unlock a memory pack"""
    memory_id: str
    payer: str = Field(default="demo-user")


class MemoryUnlockResponse(BaseModel):
    """Response after unlocking memory pack"""
    grant_id: str
    memory_id: str
    expires_at: datetime
    payment_id: str
    receipt: Dict[str, Any]


class MemoryAccessRequest(BaseModel):
    """Request to access memory with grant"""
    grant_id: str


class GenerateAnswerRequest(BaseModel):
    """Request to generate an answer"""
    question: str
    memory_grant_id: Optional[str] = None  # If provided, use memory pack


class GenerateAnswerResponse(BaseModel):
    """Generated answer response"""
    question: str
    answer: str
    used_memory: bool
    memory_title: Optional[str] = None
    sources: Optional[List[str]] = None
    generated_at: datetime
