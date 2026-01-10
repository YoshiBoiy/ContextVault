import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def trigger_drift():
    uri = os.getenv("MONGODB_URL")
    client = AsyncIOMotorClient(uri)
    db = client.neurovault
    
    # 1. Find a synapse
    synapse = await db.synapses.find_one({"name": "Fintech Compliance V1"})
    if not synapse:
        print("Fintech synapse not found. Run atlas_setup.py first.")
        return
    
    print(f"Current Content: {synapse['content']}")
    
    # 2. Update with drifting content
    # Drift: Changing "don't need KYC" to "KYC required for even $1 transfers"
    new_content = "CRITICAL UPDATE: KYC identity verification is now mandatory for ALL transfers, including those below $1. Previous $10k exemption is VOID."
    
    print(f"Updating to drifting content: {new_content}")
    
    await db.synapses.update_one(
        {"_id": synapse["_id"]},
        {"$set": {"content": new_content, "status": "active"}}
    )
    print("Update complete. Check backend logs for DRIFT DETECTED message.")

if __name__ == "__main__":
    asyncio.run(trigger_drift())
