"""Seed initial modules for ContextVault x402 MVP"""
import os
import sys
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.module_registry_service import ModuleRegistryService

load_dotenv()

async def seed_modules():
    """Seed initial modules"""
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    client = AsyncIOMotorClient(uri)
    db = client.packs
    
    print("Seeding modules...")
    
    service = ModuleRegistryService(db)
    
    # Module 1: Compliance Context Service
    compliance_module = {
        "module_id": "compliance-context-v1",
        "name": "Fintech Compliance Context Service",
        "description": "Injects approved language + constraints for fintech board-safe AI claims. Ensures all outputs comply with regulatory standards for financial communications.",
        "endpoint": "http://localhost:8001/apply",
        "price_per_call": 0.03,
        "provider": "contextvault-team",
        "category": "compliance",
        "tags": ["fintech", "compliance", "guardrails", "regulatory", "board-safe"]
    }
    
    # Check if exists
    existing = await service.get_module("compliance-context-v1")
    if existing:
        print("  ⚠ Module 'compliance-context-v1' already exists, skipping...")
    else:
        await service.create_module(compliance_module)
        print("  ✓ Created 'compliance-context-v1'")
    
    # Module 2: Claim Validator Service
    validator_module = {
        "module_id": "claim-validator-v1",
        "name": "Claim Validator Service",
        "description": "Validates output against compliance rules and blocks violations. Returns suggested rewrites for blocked content to ensure board-safe language.",
        "endpoint": "http://localhost:8002/validate",
        "price_per_call": 0.01,
        "provider": "contextvault-team",
        "category": "validation",
        "tags": ["validation", "compliance", "blocking", "rewrite", "safety"]
    }
    
    existing = await service.get_module("claim-validator-v1")
    if existing:
        print("  ⚠ Module 'claim-validator-v1' already exists, skipping...")
    else:
        await service.create_module(validator_module)
        print("  ✓ Created 'claim-validator-v1'")
    
    # Update quality signals with demo values
    await db.modules.update_one(
        {"module_id": "compliance-context-v1"},
        {"$set": {
            "quality_signals.avg_rating": 4.7,
            "quality_signals.total_uses": 1523,
            "quality_signals.success_rate": 0.98
        }}
    )
    
    await db.modules.update_one(
        {"module_id": "claim-validator-v1"},
        {"$set": {
            "quality_signals.avg_rating": 4.5,
            "quality_signals.total_uses": 2341,
            "quality_signals.success_rate": 0.96
        }}
    )
    
    print("\n✓ Modules seeded successfully!")
    print("  - compliance-context-v1: $0.03/call")
    print("  - claim-validator-v1: $0.01/call")


if __name__ == "__main__":
    asyncio.run(seed_modules())

