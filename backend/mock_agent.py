import asyncio
import websockets
import json
import os

async def mock_agent(agent_id: str):
    # WebSocket URL - use environment variable or default
    ws_host = os.getenv("WS_HOST", "localhost")
    ws_port = os.getenv("WS_PORT", "8000")
    uri = f"ws://{ws_host}:{ws_port}/ws/swarm"
    async with websockets.connect(uri) as websocket:
        print(f"Agent {agent_id} connected to ContextVault")
        try:
            while True:
                message = await websocket.recv()
                data = json.loads(message)
                if data["type"] == "CONTEXT_ITEM_UPDATE":
                    item = data["data"]
                    print(f"\n[UPDATE] Agent {agent_id} received context item update!")
                    print(f"New Context: {item.get('content_text', 'No content')}")
                    print("Action: UPDATING CONTEXT...")
        except websockets.exceptions.ConnectionClosed:
            print(f"Agent {agent_id} disconnected")

if __name__ == "__main__":
    asyncio.run(mock_agent("Alpha-1"))
