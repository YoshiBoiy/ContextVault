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

# Add parent directory to Python path to enable imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables from .env file
load_dotenv()

# MongoDB Atlas Config
# Password is URL-encoded: @ becomes %40
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
client = AsyncIOMotorClient(MONGODB_URL)
db = client.packs

# Make db available as dependency
from backend.dependencies import set_db
set_db(db)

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
async def watch_context_items():
    """Watch for changes in the context_items collection and broadcast to connected clients"""
    while True:
        try:
            print("ContextVault: Starting Atlas Change Stream listener...")
            # Test connection first
            await client.admin.command('ping')
            print("✓ MongoDB connection verified")
            
            # Open change stream on context_items
            async with db.context_items.watch(
                full_document="updateLookup",
                pipeline=[{"$match": {"operationType": {"$in": ["insert", "update", "replace"]}}}]
            ) as stream:
                print("✓ ContextVault: Successfully attached to context_items Change Stream.")
                
                async for change in stream:
                    try:
                        operation_type = change.get("operationType")
                        print(f"ContextVault: [CHANGE] {operation_type} detected")
                        
                        # Handle different operation types
                        if operation_type in ["insert", "update", "replace"]:
                            # For updates, we need the full document
                            if "fullDocument" in change:
                                updated_item = change["fullDocument"]
                            elif "documentKey" in change and operation_type == "update":
                                # For updates without fullDocument, fetch the document
                                doc_id = change["documentKey"].get("_id")
                                updated_item = await db.context_items.find_one({"_id": doc_id})
                                if not updated_item:
                                    print(f"Warning: Document {doc_id} not found after update")
                                    continue
                            else:
                                print(f"Warning: No document data in change event: {change}")
                                continue
                            
                            # Clean up _id for JSON serialization
                            if "_id" in updated_item:
                                updated_item["_id"] = str(updated_item["_id"])
                            
                            item_id = updated_item.get('_id', 'Unknown')
                            print(f"ContextVault: [UPDATE] Context item updated: {item_id}")
                            
                            payload = {
                                "type": "CONTEXT_ITEM_UPDATE",
                                "data": updated_item
                            }
                            
                            # Broadcast to all connected clients
                            await manager.broadcast(json.dumps(payload))
                            print(f"✓ Broadcasted update for context item: {item_id}")
                        else:
                            print(f"ContextVault: Ignoring operation type: {operation_type}")
                            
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

# FastAPI app with lifespan handler
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start the change stream listener in the background
    asyncio.create_task(watch_context_items())
    yield
    # Shutdown: Cleanup if needed
    pass

app = FastAPI(title="ContextVault x402 MVP API", lifespan=lifespan)

# Add CORS middleware to allow frontend requests
# Get allowed origins from environment variable or default to localhost for development
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"status": "ContextVault x402 MVP API Live"}

@app.get("/api/context-items")
async def get_context_items(pack_id: str = None, limit: int = 20):
    """Get context items from the database, optionally filtered by pack_id"""
    try:
        query = {}
        if pack_id:
            query["pack_id"] = pack_id
        
        items = []
        async for item in db.context_items.find(query).limit(limit):
            item["_id"] = str(item["_id"])
            # Don't return embeddings in list view
            if "content_embedding" in item:
                del item["content_embedding"]
            items.append(item)
        return {"items": items, "count": len(items)}
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

# Context packs route moved to backend/routes/context_packs.py for consistency
# Keeping this as a fallback that uses the service
@app.get("/api/context-packs")
async def get_context_packs(space: str = None, limit: int = 100):
    """Get context packs from MongoDB (fallback route - prefer using router)"""
    try:
        from backend.services.context_service import ContextService
        service = ContextService(db)
        result = await service.list_packs(space=space, limit=limit)
        return result
    except Exception as e:
        print(f"Error fetching context packs: {e}")
        import traceback
        traceback.print_exc()
        # Fallback to direct query
        query = {}
        if space:
            query["space"] = space
        packs = []
        async for pack in db.context_packs.find(query).limit(limit):
            pack["_id"] = str(pack["_id"])
            packs.append(pack)
        return {"packs": packs, "count": len(packs)}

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

# Include all API routes
from backend.routes import modules, payments, invoke, orchestrate, context_items, context_packs

app.include_router(modules.router)
app.include_router(payments.router)
app.include_router(invoke.router)
app.include_router(orchestrate.router)
app.include_router(context_items.router)
app.include_router(context_packs.router)

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host=host, port=port)
