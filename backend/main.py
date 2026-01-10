from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio
import json
import os
import sys
import time
from typing import List, Dict
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to Python path to enable imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from drift_detector import detect_semantic_drift
    from jury_agent import JuryAgent
    from marketplace_agent import MarketplaceAgent
except ImportError:
    from .drift_detector import detect_semantic_drift
    from .jury_agent import JuryAgent
    from .marketplace_agent import MarketplaceAgent

app = FastAPI(title="ContextVault x402 MVP API")

# Allow CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB Atlas Config - Reconciled to 'packs' database for ContextVault rebranding
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
client = AsyncIOMotorClient(MONGODB_URL)
db = client.packs  # Rebranded from 'neurovault' to 'packs'

# Register DB in dependencies
from backend.dependencies import set_db
set_db(db)

# Initialize Agents
jury = JuryAgent(MONGODB_URL)
marketplace_agent = MarketplaceAgent(MONGODB_URL)

# Include modular routes from ContextVault implementation
try:
    from backend.routes import payments, modules, orchestrate, invoke
    app.include_router(payments.router)
    app.include_router(modules.router)
    app.include_router(orchestrate.router)
    app.include_router(invoke.router)
except ImportError as e:
    print(f"Warning: Could not include some modular routes: {e}")

# Track connected agents
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                disconnected.append(connection)
        
        for conn in disconnected:
            self.disconnect(conn)

manager = ConnectionManager()
app.state.manager = manager

# Change Stream Listener - Watching 'context_items' collection
async def watch_context_items():
    while True:
        try:
            print("ContextVault: Starting Atlas Change Stream listener...")
            await client.admin.command('ping')
            print("✓ MongoDB connection verified")
            
            async with db.context_items.watch(full_document="updateLookup") as stream:
                print("✓ ContextVault: Successfully attached to context_items Change Stream.")
                async for change in stream:
                    op_type = change["operationType"]
                    doc = change.get("fullDocument", {})
                    doc_id = str(change["documentKey"]["_id"])
                    
                    if op_type in ["insert", "update", "replace"]:
                        updated_fields = change.get("updateDescription", {}).get("updatedFields", {})
                        new_content = updated_fields.get("content") or doc.get("content") or doc.get("content_text")
                        
                        if new_content:
                            print(f"ContextVault: Change detected [{op_type}] for {doc_id}")
                            
                            # Simple keywords-based drift demo trigger
                            drift_score = 0.0
                            if "[SEMANTIC DRIFT]" in str(new_content) or "KYC mandatory" in str(new_content):
                                drift_score = 0.8
                            
                            if drift_score > 0.3:
                                jury_result = await jury.evaluate_update(doc_id, new_content)
                                signal = {
                                    "type": "PIVOT",
                                    "synapse_id": doc_id,
                                    "reason": jury_result["reasoning"],
                                    "action": jury_result["verdict"]
                                }
                            else:
                                signal = {
                                    "type": "UPDATE",
                                    "synapse_id": doc_id,
                                    "content": new_content,
                                    "data": {
                                        "synapse_id": doc.get("synapse_id") or doc_id,
                                        "status": doc.get("status") or doc.get("validation_status") or "active",
                                        "name": doc.get("name") or "Neural Synapse"
                                    }
                                }
                            
                            await manager.broadcast(json.dumps(signal))
        except Exception as e:
            print(f"Error in Change Stream: {e}")
            await asyncio.sleep(5)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(watch_context_items())

# Legacy / Demo Endpoints
@app.get("/api/marketplace")
async def get_marketplace_synapses():
    try:
        packs = []
        async for pack in db.marketplace.find({}):
            pack["_id"] = str(pack["_id"])
            packs.append(pack)
        return packs
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/marketplace/seed")
async def seed_marketplace_pack():
    try:
        new_pack = {
            "synapse_id": f"expert_{int(time.time())}",
            "name": "Viral Trend Detector",
            "category": "Marketing",
            "price": "1.20 NEURO",
            "author": "NeuroBot",
            "description": "Real-time viral trend discovery for agentic social media swarms.",
            "rating": 5.0,
            "installs": "0"
        }
        await db.marketplace.insert_one(new_pack)
        return {"status": "success", "message": "Marketplace pack added"}
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/marketplace/search")
async def search_marketplace(query: str):
    try:
        result = await marketplace_agent.search_and_propose(query)
        return result
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/marketplace/pay")
async def pay_for_synapse(tx_hash: str, synapse_id: str):
    try:
        result = await marketplace_agent.process_x402_transaction(tx_hash, synapse_id)
        # Broadcast activation to swarm for live feedback
        signal = {
            "type": "MODULE_ACTIVATED",
            "synapse_id": synapse_id,
            "tx_hash": tx_hash,
            "data": {
                "synapse_id": synapse_id,
                "name": synapse_id.replace("_", " ").title(),
                "status": "active",
                "message": f"X402 Grant: {synapse_id} is now ACTIVE"
            }
        }
        await manager.broadcast(json.dumps(signal))
        return result
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/synapses/test")
async def trigger_test_impulse():
    """Trigger a mock update in Atlas to fire Change Stream"""
    try:
        print("Broadcasting test impulse...")
        await db.context_items.update_one(
            {"synapse_id": "fintech_001"},
            {"$set": {
                "name": "Fintech Compliance V1",
                "content": f"Updated context pulse at {time.time()}",
                "status": "active",
                "updated_at": time.time()
            }},
            upsert=True
        )
        return {"status": "success", "message": "Impulse broadcasted to swarm"}
    except Exception as e:
        print(f"Impulse Failed: {e}")
        return {"error": str(e)}

@app.post("/api/governance/drift-demo")
async def trigger_drift_demo():
    """Trigger a semantic drift update to summon the Jury Agent"""
    try:
        print("Triggering drift demo...")
        await db.context_items.update_one(
            {"synapse_id": "fintech_001"},
            {"$set": {
                "content": "Flash Guidance: KYC mandated for ALL stablecoin transfers regardless of amount. [SEMANTIC DRIFT]",
                "status": "active"
            }},
            upsert=True
        )
        return {"status": "success", "message": "Semantic drift detected. Summoning Jury Agent..."}
    except Exception as e:
        print(f"Drift Demo Failed: {e}")
        return {"error": str(e)}

@app.websocket("/ws/swarm")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
