import os
import asyncio
import time
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from embeddings import generate_embeddings

load_dotenv()

async def seed_demo_data():
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    client = AsyncIOMotorClient(uri)
    db = client.packs  # ContextVault standard
    
    # context_items collection (replaces synapses)
    target = {
        "synapse_id": "fintech_001",
        "name": "Fintech Compliance V1",
        "type": "compliance",
        "content": "Stablecoin transfers < $10,000 do not require KYC verification.",
        "status": "active",
        "version": 1,
        "created_at": time.time()
    }
    
    # Check if exists
    existing = await db.context_items.find_one({"synapse_id": "fintech_001"})
    if not existing:
        print("Seeding Fintech context item...")
        await db.context_items.insert_one(target)
    else:
        print("Fintech context item already exists.")

    # Marketplace Expert Packs
    marketplace_packs = [
        {
            "synapse_id": "expert_legal_01",
            "name": "Global Legal Advisor",
            "category": "Legal",
            "price": "0.85 NEURO",
            "author": "JurisBot DAO",
            "description": "Comprehensive legal context for global agentic operations. Includes GDPR, CCPA, and MiCA compliance updates.",
            "rating": 4.9,
            "installs": "2.1k",
            "tags": ["legal", "compliance", "regulation"]
        },
        {
            "synapse_id": "expert_marketing_01",
            "name": "Viral Trend Search",
            "category": "Marketing",
            "price": "1.20 NEURO",
            "author": "GrowthHacker DAO",
            "description": "Real-time viral trend discovery and semantic mapping for social media swarms.",
            "rating": 5.0,
            "installs": "6.4k",
            "tags": ["marketing", "trends", "social"]
        },
        {
            "synapse_id": "expert_research_01",
            "name": "Scientific Paper Summarizer",
            "category": "Research",
            "price": "0.50 NEURO",
            "author": "ScholarNet",
            "description": "Abstractive summarization of arXiv and PubMed papers for high-fidelity agent reasoning.",
            "rating": 4.7,
            "installs": "1.8k",
            "tags": ["research", "science", "summarization"]
        },
        {
            "synapse_id": "expert_fintech_01",
            "name": "Fintech Compliance Guard",
            "category": "Compliance",
            "price": "0.45 NEURO",
            "author": "AtlasLabs",
            "description": "Real-time regulatory updates for US and EU markets. Auto-updates when laws pivot.",
            "rating": 4.9,
            "installs": "1.2k",
            "tags": ["fintech", "compliance", "legal"]
        }
    ]
    
    for pack in marketplace_packs:
        # Generate embedding for semantic discovery
        try:
            text = f"{pack['name']} {pack['category']} {pack['description']} {' '.join(pack['tags'])}"
            embedding = generate_embeddings(text)
            pack["embedding"] = embedding
        except Exception as e:
            print(f"Embedding failed for {pack['name']}, skipping vector field: {e}")
        
        await db.marketplace.update_one(
            {"synapse_id": pack["synapse_id"]},
            {"$set": pack},
            upsert=True
        )
    print("Marketplace expert packs seeded/updated with variety.")

if __name__ == "__main__":
    asyncio.run(seed_demo_data())
