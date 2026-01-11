import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()
MONGODB_URL = os.getenv("MONGODB_URL")

async def check():
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client.packs
    
    print("=== Context Packs ===")
    count = await db.context_packs.count_documents({})
    print(f"Count: {count}")
    
    async for pack in db.context_packs.find({}).limit(5):
        title = pack.get("title", pack.get("pack_id", "Unknown"))
        pack_id = pack.get("pack_id")
        price = pack.get("priceUsd", 0)
        tags = pack.get("tags", [])
        print(f"\n  ID: {pack_id}")
        print(f"  Title: {title}")
        print(f"  Price: ${price}")
        print(f"  Tags: {tags}")
    
    client.close()

asyncio.run(check())
