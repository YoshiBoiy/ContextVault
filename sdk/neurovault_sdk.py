import asyncio
import websockets
import json
from typing import Callable, Awaitable, Any

class ContextVaultClient:
    """
    A lightweight SDK for AI agents to connect to ContextVault and receive 
    real-time context item updates from MongoDB Atlas.
    """
    def __init__(self, relay_url: str = "ws://localhost:8000/ws/swarm"):
        self.relay_url = relay_url
        self.on_update_handler: Callable[[Dict[str, Any]], Awaitable[None]] = None
        self._running = False

    def on_update(self, handler: Callable[[Dict[str, Any]], Awaitable[None]]):
        """register a handler for incoming context item updates."""
        self.on_update_handler = handler
        return handler

    async def connect(self):
        """Connect to the ContextVault relay and start listening for updates."""
        self._running = True
        print(f"Connecting to ContextVault at {self.relay_url}...")
        
        async with websockets.connect(self.relay_url) as websocket:
            print("Connected to ContextVault relay.")
            while self._running:
                try:
                    message = await websocket.recv()
                    data = json.loads(message)
                    
                    if data.get("type") == "CONTEXT_ITEM_UPDATE" and self.on_update_handler:
                        await self.on_update_handler(data["data"])
                except websockets.exceptions.ConnectionClosed:
                    print("Lost connection to ContextVault. Retrying...")
                    break
                except Exception as e:
                    print(f"Error in ContextVault SDK: {e}")

    def stop(self):
        self._running = False
