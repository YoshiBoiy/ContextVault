import asyncio
import json
import time
import sys
import os

# Add parent directory and root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def simulate_mcp_agent():
    print("🤖 [Agent] Starting Autonomous Search...")
    time.sleep(1)
    
    query = "I need a legal counselor for GDPR compliance"
    print(f"🤖 [Agent] Querying NeuroVault MCP: '{query}'")
    
    # In a real scenario, the agent (Claude/GPT) would call the MCP tool here
    # We simulate the tool interaction for the demo
    from mcp_server import search_marketplace, get_payment_manifest
    
    print("\n🛰️  [MCP] --> Calling search_marketplace...")
    search_result_raw = await search_marketplace(query)
    search_result = json.loads(search_result_raw)
    
    time.sleep(1.5)
    
    if "error" in search_result:
        print(f"❌ [Agent] Discovery failed: {search_result['error']}")
        return

    module_name = search_result.get("recommendation", "Unknown")
    synapse_id = search_result.get("synapse_data", {}).get("synapse_id")
    
    print(f"✅ [Agent] Found relevant module: {module_name} ({synapse_id})")
    print(f"🤖 [Agent] Reasoning: {search_result.get('reasoning')}")
    
    time.sleep(2)
    
    print(f"\n🤖 [Agent] I decide to acquire this context. Fetching X402 manifest for {synapse_id}...")
    print(f"🛰️  [MCP] --> Calling get_payment_manifest...")
    manifest_raw = await get_payment_manifest(synapse_id)
    manifest = json.loads(manifest_raw)
    
    time.sleep(1.5)
    
    print(f"✅ [Agent] Received X402 Manifest:")
    print(json.dumps(manifest.get("x402_payload"), indent=4))
    
    time.sleep(2)
    
    print("\n🔗 [Agent] Simulating X402 transaction execution on Base Sepolia...")
    fake_tx_hash = f"0x{os.urandom(32).hex()}"
    time.sleep(1.5)
    print(f"✅ [Agent] Transaction confirmed: {fake_tx_hash}")
    
    print(f"\n🤖 [Agent] Finalizing acquisition via MCP activate_module...")
    from mcp_server import activate_module
    activation_result_raw = await activate_module(fake_tx_hash, synapse_id)
    activation_result = json.loads(activation_result_raw)
    
    time.sleep(1)
    print(f"✅ [Agent] Server Response: {activation_result.get('message')}")
    
    print("\n🎬 [Demo] The agent has autonomously DISCOVERED, ACQUIRED, and ACTIVATED the context!")

if __name__ == "__main__":
    asyncio.run(simulate_mcp_agent())
