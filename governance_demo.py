import os
import asyncio
import json
import httpx
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def trigger_drift_demo():
    uri = os.getenv("MONGODB_URL")
    client = AsyncIOMotorClient(uri)
    db = client.neurovault
    
    # 1. Find the target synapse
    synapse = await db.synapses.find_one({"name": "Fintech Compliance V1"})
    if not synapse:
        print("Fintech synapse not found. Run atlas_setup.py first.")
        return
    
    synapse_id = str(synapse["_id"])
    print(f"--- NEUROVAULT GOVERNANCE DEMO ---")
    print(f"Target Synapse: {synapse['name']} ({synapse_id})")
    
    # 2. Perform a drifting update
    new_content = "CRITICAL REGULATION PIVOT: KYC is now mandatory for ALL transfers > $1. Previous exemptions are revoked effective immediately."
    print(f"\n[ACTION] Updating Synapse with significant semantic drift...")
    print(f"New Content: {new_content}")
    
    await db.synapses.update_one(
        {"_id": synapse["_id"]},
        {"$set": {"content": new_content, "status": "active"}}
    )
    
    # 3. Simulate the 'Immune Response' (Jury Agent Summoning)
    print(f"\n[GOVERNANCE] Semantic Drift Detected. Summoning Jury Agent...")
    
    async with httpx.AsyncClient() as client_http:
        governance_payload = {
            "synapse_id": synapse_id,
            "reported_issue": "Large semantic drift detected in compliance rules. Automated validation required."
        }
        # In a real setup, the backend watch loop does this automatically if pre-images are enabled.
        # Here we call the API to ensure the demo works flawlessly.
        response = await client_http.post(
            f"http://localhost:8000/api/governance/check",
            params=governance_payload
        )
        
        if response.status_code == 200:
            result = response.json().get("governance_report", {})
            print(f"\n[JURY VERDICT] {result.get('verdict')}")
            print(f"Reasoning: {result.get('reasoning')}")
        else:
            print(f"\n[ERROR] Governance check failed: {response.text}")

    print(f"\n--- DEMO COMPLETE: Check Dashboard for visual state change (Amber/Gray) ---")

if __name__ == "__main__":
    asyncio.run(trigger_drift_demo())
