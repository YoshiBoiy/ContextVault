import asyncio
import websockets
import json

async def mock_agent(agent_id: str):
    uri = "ws://localhost:8000/ws/swarm"
    async with websockets.connect(uri) as websocket:
        print(f"Agent {agent_id} connected to NeuroVault")
        try:
            while True:
                message = await websocket.recv()
                data = json.loads(message)
                if data["type"] == "SYNAPSE_UPDATE":
                    synapse = data["data"]
                    print(f"\n[IMPULSE] Agent {agent_id} received synapse update!")
                    print(f"New Rule: {synapse.get('content', 'No content')}")
                    print("Action: PIVOTING REASONING...")
        except websockets.exceptions.ConnectionClosed:
            print(f"Agent {agent_id} disconnected")

if __name__ == "__main__":
    asyncio.run(mock_agent("Alpha-1"))
