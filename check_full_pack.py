import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
import json

load_dotenv()
MONGODB_URL = os.getenv("MONGODB_URL")

async def check():
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client.packs
    
    print("=== First Context Pack (Full) ===")
    pack = await db.context_packs.find_one({})
    if pack:
        pack['_id'] = str(pack['_id'])
        print(json.dumps(pack, indent=2, default=str))
    
    client.close()

asyncio.run(check())
