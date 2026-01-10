import os
import sys
import json
import asyncio
from typing import Dict, Any, List
# Add project root to sys.path for embeddings.py
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server.fastmcp import FastMCP
from motor.motor_asyncio import AsyncIOMotorClient
from marketplace_agent import MarketplaceAgent
from dotenv import load_dotenv

load_dotenv()

# Initialize FastMCP Server
mcp = FastMCP("ContextVault Search Agent")

# MongoDB Connection
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
marketplace_agent = MarketplaceAgent(MONGODB_URL)

@mcp.tool()
async def search_marketplace(query: str) -> str:
    """
    Search the ContextVault marketplace for relevant context modules.
    Use semantic query to find legal, compliance, research, or marketing expertise.
    Returns a list of modules, their descriptions, and X402 payment manifests.
    """
    print(f"🛰️ MCP Tool Called: search_marketplace(query='{query}')")
    try:
        result = await marketplace_agent.search_and_propose(query)
        print(f"✅ Found {len(result.get('synapse_data', {})) if 'synapse_data' in result else 0} matches")
        return json.dumps(result, indent=2)
    except Exception as e:
        print(f"❌ Error: {e}")
        return json.dumps({"error": str(e)})

@mcp.tool()
async def get_payment_manifest(module_id: str) -> str:
    """
    Retrieve the X402 payment payload for a specific module by its ID.
    This payload should be used to initiate an X402 transaction.
    """
    print(f"💳 MCP Tool Called: get_payment_manifest(module_id='{module_id}')")
    try:
        # Fallback to a general lookup if not in a search context
        # In a real scenario, this would fetch the most recent price/wallet from DB
        db = marketplace_agent.db
        module = await db.modules.find_one({"module_id": module_id})
        if not module:
            module = await db.marketplace.find_one({"synapse_id": module_id})
            
        if not module:
            return json.dumps({"error": f"Module {module_id} not found"})
            
        price = module.get("price") or f"{module.get('price_per_call', 0.45)} NEURO"
        amount = str(price).split(" ")[0] if isinstance(price, str) else "0.45"
        
        manifest = {
            "module_id": module_id,
            "x402_payload": {
                "recipient_wallet": os.getenv("RECIPIENT_WALLET", "0x742d35Cc6634C0532925a3b844Bc454e4438f44e"),
                "amount": amount,
                "currency": os.getenv("DEFAULT_CURRENCY", "NEURO"),
                "protocol": "X402",
                "memo": f"Context Acquisition: {module.get('name', module_id)}"
            }
        }
        return json.dumps(manifest, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

@mcp.tool()
async def activate_module(tx_hash: str, module_id: str) -> str:
    """
    Finalize the module acquisition after the X402 payment is executed on-chain.
    This informs the ContextVault that the payment is complete, triggering live swarm activation.
    """
    print(f"🚀 MCP Tool Called: activate_module(tx_hash='{tx_hash}', module_id='{module_id}')")
    try:
        # We call the main backend API so it broadcasts the activation to the visualizer
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:8000/api/marketplace/pay",
                params={"tx_hash": tx_hash, "synapse_id": module_id}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Module {module_id} activated and broadcasted to swarm")
                return json.dumps(result, indent=2)
            else:
                # Fallback if main API is down
                result = await marketplace_agent.process_x402_transaction(tx_hash, module_id)
                print(f"⚠️  Main API unreachable, module activated locally: {module_id}")
                return json.dumps(result, indent=2)
    except Exception as e:
        print(f"❌ Activation Error: {e}")
        # Final fallback
        result = await marketplace_agent.process_x402_transaction(tx_hash, module_id)
        return json.dumps(result, indent=2)

@mcp.resource("config://network")
def get_network_info() -> str:
    """Returns the supported network for X402 transactions."""
    return "Base Sepolia (EIP-155:84532)"

if __name__ == "__main__":
    # Run the server via stdio for MCP clients
    mcp.run()
