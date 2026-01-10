from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio
import json
import os
import time
from typing import List, Dict
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = FastAPI()

# MongoDB Atlas Config
# Password is URL-encoded: @ becomes %40
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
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
        """Broadcast message to all connected clients, removing dead connections"""
        disconnected = []
        for i, connection in enumerate(self.active_connections):
            try:
                await connection.send_text(message)
            except Exception as e:
                print(f"Error sending to client {i}: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            if conn in self.active_connections:
                self.active_connections.remove(conn)
        
        if disconnected:
            print(f"Removed {len(disconnected)} disconnected client(s). Active connections: {len(self.active_connections)}")

manager = ConnectionManager()

# Change Stream Listener with retry logic
async def watch_synapses():
    """Watch for changes in the synapses collection and broadcast to connected clients"""
    while True:
        try:
            print("NeuroVault: Starting Atlas Change Stream listener...")
            # Test connection first
            await client.admin.command('ping')
            print("✓ MongoDB connection verified")
            
            # Open change stream
            async with db.synapses.watch(
                full_document="updateLookup",
                pipeline=[{"$match": {"operationType": {"$in": ["insert", "update", "replace"]}}}]
            ) as stream:
                print("✓ NeuroVault: Successfully attached to synapses Change Stream.")
                
                async for change in stream:
                    try:
                        operation_type = change.get("operationType")
                        print(f"NeuroVault: [CHANGE] {operation_type} detected")
                        
                        # Handle different operation types
                        if operation_type in ["insert", "update", "replace"]:
                            # For updates, we need the full document
                            if "fullDocument" in change:
                                updated_synapse = change["fullDocument"]
                            elif "documentKey" in change and operation_type == "update":
                                # For updates without fullDocument, fetch the document
                                doc_id = change["documentKey"].get("_id")
                                updated_synapse = await db.synapses.find_one({"_id": doc_id})
                                if not updated_synapse:
                                    print(f"Warning: Document {doc_id} not found after update")
                                    continue
                            else:
                                print(f"Warning: No document data in change event: {change}")
                                continue
                            
                            # Clean up _id for JSON serialization
                            if "_id" in updated_synapse:
                                updated_synapse["_id"] = str(updated_synapse["_id"])
                            
                            synapse_name = updated_synapse.get('name', 'Unknown')
                            print(f"NeuroVault: [IMPULSE] Synapse updated: {synapse_name}")
                            
                            payload = {
                                "type": "SYNAPSE_UPDATE",
                                "data": updated_synapse
                            }
                            
                            # Broadcast to all connected clients
                            await manager.broadcast(json.dumps(payload))
                            print(f"✓ Broadcasted update for: {synapse_name}")
                        else:
                            print(f"NeuroVault: Ignoring operation type: {operation_type}")
                            
                    except Exception as e:
                        print(f"Error processing change event: {e}")
                        import traceback
                        traceback.print_exc()
                        
        except Exception as e:
            print(f"✗ Error watching change stream: {e}")
            print(f"  Error type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            print("Retrying in 5 seconds...")
            await asyncio.sleep(5)

@app.on_event("startup")
async def startup_event():
    # Start the change stream listener in the background
    asyncio.create_task(watch_synapses())

@app.get("/")
async def root():
    return {"status": "NeuroVault Relay Live"}

@app.get("/api/synapses")
async def get_synapses():
    """Get all synapses from the database"""
    try:
        synapses = []
        async for synapse in db.synapses.find({}):
            synapse["_id"] = str(synapse["_id"])
            synapses.append(synapse)
        return {"synapses": synapses, "count": len(synapses)}
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

@app.post("/api/synapses/test")
async def test_synapse_update():
    """Test endpoint to create/update a synapse and trigger change stream"""
    try:
        test_synapse = {
            "name": f"Test Synapse {int(time.time())}",
            "type": "test",
            "content": "This is a test synapse to verify change streams are working",
            "version": 1,
            "status": "active",
            "created_at": time.time()
        }
        result = await db.synapses.insert_one(test_synapse)
        return {
            "status": "success",
            "message": "Test synapse created",
            "id": str(result.inserted_id),
            "synapse": {**test_synapse, "_id": str(result.inserted_id)},
            "active_connections": len(manager.active_connections)
        }
    except Exception as e:
        import traceback
        return {"error": str(e), "type": type(e).__name__, "traceback": traceback.format_exc()}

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
