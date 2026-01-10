#!/usr/bin/env python3
"""
AI Demo Agent - An intelligent agent that searches, purchases, and uses context packs
This demonstrates the full ContextVault x402 payment flow with AI decision-making

Features:
- Uses OpenAI to reason about tasks and select appropriate modules
- Generates intelligent input text based on module capabilities
- Makes cost/benefit decisions about purchases
- Falls back to heuristics if OpenAI API key is not available

Usage:
    python3 demo_agent.py "I need to create a compliance report for fintech"
    python3 demo_agent.py  # Uses default task

Requires:
    - OPENAI_API_KEY in .env (optional, will use heuristics if not set)
    - Backend services running on localhost:8000
"""
import asyncio
import httpx
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configuration
BACKEND_URL = "http://localhost:8000/api"
AGENT_NAME = "ai_demo_agent_001"
PAYER_ID = "ai_demo_agent_001"


class AIDemoAgent:
    def __init__(self, backend_url: str = BACKEND_URL, payer_id: str = PAYER_ID):
        self.backend_url = backend_url
        self.payer_id = payer_id
        self.client = httpx.AsyncClient(timeout=30.0)
        
        # Initialize OpenAI client (optional - will use mock if key not set)
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            self.llm = OpenAI(api_key=openai_key)
            self.use_ai = True
        else:
            self.llm = None
            self.use_ai = False
            print("⚠️  OPENAI_API_KEY not set. Agent will use simple heuristics instead of AI.")
    
    async def log(self, message: str, level: str = "INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    async def ai_reason(self, task: str, context: Dict) -> Dict:
        """Use AI to reason about the task and make decisions"""
        if not self.use_ai:
            # Fallback to simple heuristics
            return {
                "search_query": task if task else "compliance validation",
                "selected_module_index": 0,
                "input_text": f"Process this task: {task}",
                "reasoning": "Using heuristics (no AI key available)"
            }
        
        try:
            await self.log("🧠 Using AI to reason about task...")
            
            modules_info = ""
            if "available_modules" in context:
                modules_info = "\n".join([
                    f"- {m['module_id']}: {m['name']} (${m['price_per_call']:.2f}) - {m['description'][:100]}"
                    for m in context.get("available_modules", [])[:5]
                ])
            
            prompt = f"""You are an AI agent that needs to accomplish this task: {task}

Available context modules:
{modules_info if modules_info else "None yet - need to search first"}

Based on the task, provide a JSON response with:
1. "search_query": A search query to find relevant modules
2. "selected_module_index": Index of best module (0-based) if modules are available
3. "input_text": The input text to send to the selected module
4. "reasoning": Brief explanation of your choices

Task: {task}
Context: {json.dumps(context, indent=2)}

Respond ONLY with valid JSON, no markdown formatting:"""

            response = self.llm.chat.completions.create(
                model="gpt-4o-mini",  # Using mini for faster/cheaper responses
                messages=[
                    {"role": "system", "content": "You are a helpful AI agent that makes decisions about which context modules to use. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )
            
            result = json.loads(response.choices[0].message.content)
            await self.log(f"💭 AI Reasoning: {result.get('reasoning', 'No reasoning provided')}")
            return result
            
        except Exception as e:
            await self.log(f"⚠️  AI reasoning failed: {e}. Using fallback.", "WARNING")
            return {
                "search_query": task if task else "compliance validation",
                "selected_module_index": 0,
                "input_text": f"Process this task: {task}",
                "reasoning": f"Fallback due to error: {str(e)}"
            }
    
    async def ai_select_module(self, task: str, modules: List[Dict]) -> Optional[Dict]:
        """Use AI to select the best module for the task"""
        if not modules:
            return None
        
        if len(modules) == 1:
            await self.log("📦 Only one module available, selecting it.")
            return modules[0]
        
        context = {
            "task": task,
            "available_modules": modules,
            "budget_consideration": "Prefer modules with good quality signals and reasonable prices"
        }
        
        decision = await self.ai_reason(task, context)
        selected_index = decision.get("selected_module_index", 0)
        
        if 0 <= selected_index < len(modules):
            selected = modules[selected_index]
            await self.log(f"🤖 AI selected: {selected['name']} (index {selected_index})")
            await self.log(f"   Reasoning: {decision.get('reasoning', 'No reasoning')}")
            return selected
        else:
            await self.log(f"⚠️  Invalid module index {selected_index}, selecting first module")
            return modules[0]
    
    async def ai_generate_input(self, task: str, module: Dict) -> str:
        """Use AI to generate appropriate input text for a module"""
        if not self.use_ai:
            return f"Please help me with: {task}. Module context: {module.get('description', '')[:100]}"
        
        try:
            prompt = f"""Generate input text for a context module based on this task:

Task: {task}
Module: {module['name']}
Module Description: {module['description']}
Module Category: {module.get('category', 'general')}

Generate a specific, actionable input text that would make good use of this module's capabilities.
Keep it concise (1-2 sentences) but specific."""

            response = self.llm.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You generate concise, specific input text for context modules."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=150
            )
            
            generated_text = response.choices[0].message.content.strip()
            await self.log(f"📝 AI-generated input: {generated_text[:100]}...")
            return generated_text
            
        except Exception as e:
            await self.log(f"⚠️  AI input generation failed: {e}. Using fallback.", "WARNING")
            return f"Please process this task: {task}. Context: {module.get('description', '')[:100]}"
    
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
    
    async def run_demo(self, task: Optional[str] = None):
        """Run a complete AI-powered demo flow"""
        await self.log("=" * 80)
        await self.log(f"🤖 Starting AI Demo Agent: {self.payer_id}")
        if self.use_ai:
            await self.log("🧠 AI Reasoning: ENABLED")
        else:
            await self.log("⚠️  AI Reasoning: DISABLED (using heuristics)")
        await self.log("=" * 80)
        
        # Use AI to determine search query if task provided
        if task:
            await self.log(f"📋 Task: {task}")
            context = {"task": task}
            ai_decision = await self.ai_reason(task, context)
            search_query = ai_decision.get("search_query", task)
            await self.log(f"🔍 AI suggests searching for: '{search_query}'")
        else:
            search_query = None
        
        # Step 1: List or search for modules
        await self.log("")
        if search_query:
            modules = await self.search_modules(search_query)
        else:
            modules = await self.list_modules()
        
        if not modules:
            await self.log("❌ No modules found. Cannot continue demo.", "ERROR")
            return None
        
        # Step 2: Use AI to select the best module
        await self.log("")
        await self.log("🤖 Using AI to select the best module for the task...")
        selected_module = await self.ai_select_module(task or "general processing", modules)
        
        if not selected_module:
            await self.log("❌ Failed to select module. Cannot continue.", "ERROR")
            return None
        
        module_id = selected_module["module_id"]
        await self.log(f"📦 Selected: {selected_module['name']} ({module_id})")
        
        # Step 3: Get quote
        await self.log("")
        quote = await self.get_quote(module_id)
        if not quote:
            await self.log("❌ Failed to get quote. Cannot continue.", "ERROR")
            return None
        
        # Step 4: Purchase/Unlock
        await self.log("")
        purchase_result = await self.purchase_module(module_id)
        if not purchase_result:
            await self.log("❌ Purchase failed. Cannot continue.", "ERROR")
            return None
        
        grant_id = purchase_result["grant_id"]
        payment_id = purchase_result["payment_id"]
        
        # Step 5: Use AI to generate input text
        await self.log("")
        await self.log("📝 Using AI to generate input text for the module...")
        input_text = await self.ai_generate_input(task or "Process this request", selected_module)
        
        # Step 6: Invoke the module
        await self.log("")
        invocation_result = await self.invoke_module(
            module_id=module_id,
            grant_id=grant_id,
            input_text=input_text
        )
        
        # Summary
        await self.log("")
        await self.log("=" * 80)
        await self.log("📊 Demo Summary:")
        await self.log("=" * 80)
        if task:
            await self.log(f"   Task: {task}")
        await self.log(f"   Module: {selected_module['name']}")
        await self.log(f"   Payment ID: {payment_id}")
        await self.log(f"   Grant ID: {grant_id}")
        await self.log(f"   Price Paid: ${quote['price']:.2f}")
        await self.log(f"   Input: {input_text[:80]}...")
        await self.log(f"   Invocation: {'✅ Success' if invocation_result else '❌ Failed'}")
        if invocation_result and invocation_result.get('output'):
            output_preview = invocation_result.get('output', '')[:150]
            await self.log(f"   Output: {output_preview}...")
        await self.log("=" * 80)
        
        return {
            "task": task,
            "module_id": module_id,
            "payment_id": payment_id,
            "grant_id": grant_id,
            "quote": quote,
            "purchase": purchase_result,
            "invocation": invocation_result,
            "input_text": input_text
        }
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


async def main():
    """Main entry point"""
    import sys
    
    # Parse command line arguments - now accepts a task description
    task = None
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
    else:
        # Default tasks if none provided
        task = "I need to create a compliance report for a fintech board meeting about stablecoin adoption"
    
    agent = AIDemoAgent()
    try:
        result = await agent.run_demo(task=task)
        if result:
            print("\n✅ AI Demo completed successfully!")
            print(f"Check the logs page at http://localhost:3000/logs to see this purchase.")
            if agent.use_ai:
                print("🧠 AI reasoning was used to select modules and generate inputs.")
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
