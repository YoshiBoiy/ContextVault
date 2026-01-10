#!/usr/bin/env python3
"""
Demo Agent - Simulates an agent that searches, purchases, and uses context packs
This demonstrates the full ContextVault x402 payment flow
"""
import asyncio
import httpx
import json
from datetime import datetime
from typing import Dict, List, Optional

# Configuration
BACKEND_URL = "http://localhost:8000/api"
AGENT_NAME = "demo_agent_001"
PAYER_ID = "demo_agent_001"


class DemoAgent:
    def __init__(self, backend_url: str = BACKEND_URL, payer_id: str = PAYER_ID):
        self.backend_url = backend_url
        self.payer_id = payer_id
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def log(self, message: str, level: str = "INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    async def search_modules(self, query: str, limit: int = 5) -> List[Dict]:
        """Search for modules using semantic search"""
        await self.log(f"🔍 Searching for modules: '{query}'")
        try:
            response = await self.client.post(
                f"{self.backend_url}/modules/search",
                json={"query": query, "limit": limit}
            )
            response.raise_for_status()
            data = response.json()
            results = data.get("results", [])
            await self.log(f"✅ Found {len(results)} modules matching '{query}'")
            for i, module in enumerate(results, 1):
                await self.log(f"   {i}. {module['name']} (${module['price_per_call']:.2f}) - {module['description'][:60]}...")
            return results
        except Exception as e:
            await self.log(f"❌ Search failed: {e}", "ERROR")
            return []
    
    async def list_modules(self) -> List[Dict]:
        """List all available modules"""
        await self.log("📋 Listing all available modules...")
        try:
            response = await self.client.get(f"{self.backend_url}/modules")
            response.raise_for_status()
            data = response.json()
            modules = data.get("modules", [])
            await self.log(f"✅ Found {len(modules)} available modules")
            return modules
        except Exception as e:
            await self.log(f"❌ Failed to list modules: {e}", "ERROR")
            return []
    
    async def get_quote(self, module_id: str, invocations: int = 1) -> Optional[Dict]:
        """Get price quote for a module"""
        await self.log(f"💰 Getting quote for {module_id} ({invocations} invocation(s))...")
        try:
            response = await self.client.post(
                f"{self.backend_url}/quote",
                json={"module_id": module_id, "invocations": invocations}
            )
            response.raise_for_status()
            quote = response.json()
            await self.log(f"✅ Quote: ${quote['price']:.2f} {quote['currency']} (Quote ID: {quote['quote_id']})")
            return quote
        except Exception as e:
            await self.log(f"❌ Failed to get quote: {e}", "ERROR")
            return None
    
    async def purchase_module(self, module_id: str) -> Optional[Dict]:
        """Purchase/unlock access to a module (using demo endpoint)"""
        await self.log(f"💳 Purchasing access to {module_id}...")
        try:
            response = await self.client.post(
                f"{self.backend_url}/demo/pay",
                json={"module_id": module_id, "payer": self.payer_id}
            )
            response.raise_for_status()
            result = response.json()
            await self.log(f"✅ Purchase successful!")
            await self.log(f"   Payment ID: {result['payment_id']}")
            await self.log(f"   Grant ID: {result['grant_id']}")
            await self.log(f"   Expires at: {result['expires_at']}")
            await self.log(f"   Receipt: {result['receipt']['x402_tx_hash']}")
            return result
        except Exception as e:
            await self.log(f"❌ Purchase failed: {e}", "ERROR")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    await self.log(f"   Error details: {error_detail}", "ERROR")
                except:
                    await self.log(f"   Status: {e.response.status_code}", "ERROR")
            return None
    
    async def invoke_module(self, module_id: str, grant_id: str, input_text: str) -> Optional[Dict]:
        """Invoke a module with a grant"""
        await self.log(f"⚡ Invoking {module_id}...")
        await self.log(f"   Input: {input_text[:80]}...")
        try:
            response = await self.client.post(
                f"{self.backend_url}/invoke",
                json={
                    "module_id": module_id,
                    "grant_id": grant_id,
                    "input_text": input_text
                }
            )
            response.raise_for_status()
            result = response.json()
            await self.log(f"✅ Invocation successful!")
            await self.log(f"   Output: {result.get('output', '')[:200]}...")
            return result
        except Exception as e:
            await self.log(f"❌ Invocation failed: {e}", "ERROR")
            return None
    
    async def get_module_details(self, module_id: str) -> Optional[Dict]:
        """Get detailed information about a module"""
        await self.log(f"📄 Getting details for {module_id}...")
        try:
            response = await self.client.get(f"{self.backend_url}/modules/{module_id}")
            response.raise_for_status()
            module = response.json()
            await self.log(f"✅ Module: {module['name']}")
            await self.log(f"   Description: {module['description'][:100]}...")
            await self.log(f"   Price: ${module['price_per_call']:.2f}")
            await self.log(f"   Category: {module.get('category', 'N/A')}")
            return module
        except Exception as e:
            await self.log(f"❌ Failed to get module details: {e}", "ERROR")
            return None
    
    async def run_demo(self, search_query: Optional[str] = None):
        """Run a complete demo flow"""
        await self.log("=" * 80)
        await self.log(f"🤖 Starting Demo Agent: {self.payer_id}")
        await self.log("=" * 80)
        
        # Step 1: List or search for modules
        if search_query:
            modules = await self.search_modules(search_query)
        else:
            modules = await self.list_modules()
        
        if not modules:
            await self.log("❌ No modules found. Cannot continue demo.", "ERROR")
            return
        
        # Step 2: Select first module
        selected_module = modules[0]
        module_id = selected_module["module_id"]
        
        await self.log("")
        await self.log(f"📦 Selected module: {selected_module['name']} ({module_id})")
        
        # Step 3: Get quote
        await self.log("")
        quote = await self.get_quote(module_id)
        if not quote:
            await self.log("❌ Failed to get quote. Cannot continue.", "ERROR")
            return
        
        # Step 4: Purchase/Unlock
        await self.log("")
        purchase_result = await self.purchase_module(module_id)
        if not purchase_result:
            await self.log("❌ Purchase failed. Cannot continue.", "ERROR")
            return
        
        grant_id = purchase_result["grant_id"]
        payment_id = purchase_result["payment_id"]
        
        # Step 5: Invoke the module
        await self.log("")
        test_input = f"Hello from {self.payer_id}! I need information about {selected_module.get('category', 'your services')}."
        invocation_result = await self.invoke_module(
            module_id=module_id,
            grant_id=grant_id,
            input_text=test_input
        )
        
        # Summary
        await self.log("")
        await self.log("=" * 80)
        await self.log("📊 Demo Summary:")
        await self.log("=" * 80)
        await self.log(f"   Module: {selected_module['name']}")
        await self.log(f"   Payment ID: {payment_id}")
        await self.log(f"   Grant ID: {grant_id}")
        await self.log(f"   Price Paid: ${quote['price']:.2f}")
        await self.log(f"   Invocation: {'✅ Success' if invocation_result else '❌ Failed'}")
        await self.log("=" * 80)
        
        return {
            "module_id": module_id,
            "payment_id": payment_id,
            "grant_id": grant_id,
            "quote": quote,
            "purchase": purchase_result,
            "invocation": invocation_result
        }
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


async def main():
    """Main entry point"""
    import sys
    
    # Parse command line arguments
    search_query = None
    if len(sys.argv) > 1:
        search_query = " ".join(sys.argv[1:])
    
    agent = DemoAgent()
    try:
        result = await agent.run_demo(search_query=search_query)
        if result:
            print("\n✅ Demo completed successfully!")
            print(f"Check the logs page at http://localhost:3000/logs to see this purchase.")
        else:
            print("\n⚠️  Demo completed with errors. Check logs above.")
    except KeyboardInterrupt:
        await agent.log("Demo interrupted by user", "WARNING")
    except Exception as e:
        await agent.log(f"Fatal error: {e}", "ERROR")
        import traceback
        traceback.print_exc()
    finally:
        await agent.close()


if __name__ == "__main__":
    asyncio.run(main())
