import asyncio
import websockets
import json
from typing import Callable, Awaitable, Any

class NeuroVaultClient:
    """
    A lightweight SDK for AI agents to connect to NeuroVault and receive 
    real-time context impulses (Synapses) from MongoDB Atlas.
    """
    def __init__(self, relay_url: str = "ws://localhost:8000/ws/swarm"):
        self.relay_url = relay_url
        self.on_impulse_handler: Callable[[Dict[str, Any]], Awaitable[None]] = None
        self._running = False

    def on_impulse(self, handler: Callable[[Dict[str, Any]], Awaitable[None]]):
        """register a handler for incoming context updates."""
        self.on_impulse_handler = handler
        return handler

    async def connect(self):
        """Connect to the NeuroVault relay and start listening for impulses."""
        self._running = True
        print(f"Connecting to NeuroVault at {self.relay_url}...")
        
        async with websockets.connect(self.relay_url) as websocket:
            print("Connected to Neural Bus.")
            while self._running:
                try:
                    message = await websocket.recv()
                    data = json.loads(message)
                    
                    if data.get("type") == "SYNAPSE_UPDATE" and self.on_impulse_handler:
                        await self.on_impulse_handler(data["data"])
                except websockets.exceptions.ConnectionClosed:
                    print("Lost connection to NeuroVault. Retrying...")
                    break
                except Exception as e:
                    print(f"Error in NeuroVault SDK: {e}")

    def stop(self):
        self._running = False
