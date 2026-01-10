from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio
import json
import os
from typing import List, Dict

app = FastAPI()

# MongoDB Config (Placeholder)
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGODB_URL)
db = client.neurovault

# Track connected agents
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

# Change Stream Listener
async def watch_synapses():
    print("NeuroVault: Starting Atlas Change Stream listener...")
    try:
        async with db.synapses.watch(full_document="updateLookup") as stream:
            print("NeuroVault: Successfully attached to synapses.v1 Change Stream.")
            async for change in stream:
                if change["operationType"] in ["insert", "update", "replace"]:
                    updated_synapse = change["fullDocument"]
                    print(f"NeuroVault: [IMPULSE] Synapse updated: {updated_synapse.get('name', 'Unknown')}")
                    
                    # Clean up _id for JSON serialization
                    updated_synapse["_id"] = str(updated_synapse["_id"])
                    
                    payload = {
                        "type": "SYNAPSE_UPDATE",
                        "data": updated_synapse
                    }
                    await manager.broadcast(json.dumps(payload))
    except Exception as e:
        print(f"Error watching change stream: {e}")

@app.on_event("startup")
async def startup_event():
    # Start the change stream listener in the background
    asyncio.create_task(watch_synapses())

@app.get("/")
async def root():
    return {"status": "NeuroVault Relay Live"}

@app.websocket("/ws/swarm")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle incoming agent heartbeats if needed
            data = await websocket.receive_text()
            # Handle client-to-server messages if needed
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
