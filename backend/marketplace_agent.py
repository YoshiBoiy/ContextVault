import os
import json
from typing import List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient
from openai import OpenAI
from embeddings import generate_embeddings
from dotenv import load_dotenv

# Re-importing service for alignment if needed, or just using db directly
try:
    from services.module_registry_service import ModuleRegistryService
except ImportError:
    from .services.module_registry_service import ModuleRegistryService

load_dotenv()

class MarketplaceAgent:
    def __init__(self, mongodb_url: str):
        self.client = AsyncIOMotorClient(mongodb_url)
        self.db = self.client.packs
        api_key = os.getenv("OPENAI_API_KEY")
        self.llm = OpenAI(api_key=api_key) if api_key else None
        self.module_service = ModuleRegistryService(self.db)
        
        # Load configuration from env
        self.recipient_wallet = os.getenv("RECIPIENT_WALLET", "0x742d35Cc6634C0532925a3b844Bc454e4438f44e")
        self.default_currency = os.getenv("DEFAULT_CURRENCY", "NEURO")
        self.default_price = os.getenv("DEFAULT_PRICE", "0.45")

    async def search_and_propose(self, user_query: str) -> Dict[str, Any]:
        """
        Uses Vector Search to find relevant Modules/Synapses and proposes an X402 transaction.
        """
        # 1. Use the new ModuleRegistryService for vector search
        search_results = await self.module_service.vector_search(user_query, limit=3)
        results = search_results.get("results", [])

        # 2. Perform Keyword Search (Regex) as a primary fallback
        if not results:
            print(f"Vector search yielded nothing or embedding failed. Trying keyword search for: {user_query}")
            # Search across modules and marketplace collections using regex
            query_filter = {
                "$or": [
                    {"name": {"$regex": user_query, "$options": "i"}},
                    {"description": {"$regex": user_query, "$options": "i"}},
                    {"category": {"$regex": user_query, "$options": "i"}},
                    {"tags": {"$regex": user_query, "$options": "i"}}
                ]
            }
            results = await self.db.modules.find(query_filter).limit(3).to_list(3)
            if not results:
                results = await self.db.marketplace.find(query_filter).limit(3).to_list(3)

        # 3. Last resort fallback with diversity
        if not results:
            print("Keyword search failed. Returning diverse listings.")
            # Map of categories to search for variety
            categories = ["Legal", "Compliance", "Development", "Marketing", "Research", "Search", "Validator"]
            results = []
            seen_ids = set()
            
            for cat in categories:
                # Try both collections for variety
                item = await self.db.modules.find_one({"category": {"$regex": cat, "$options": "i"}})
                if not item:
                    item = await self.db.marketplace.find_one({"category": {"$regex": cat, "$options": "i"}})
                
                if item:
                    mid = str(item.get("_id"))
                    if mid not in seen_ids:
                        results.append(item)
                        seen_ids.add(mid)
                
                if len(results) >= 2:
                    break
            
            # Absolute last resort
            if not results:
                results = await self.db.modules.find({}).limit(2).to_list(2)
                if not results:
                    results = await self.db.marketplace.find({}).limit(2).to_list(2)

        if not results:
            return {"status": "error", "message": "No relevant synapses or modules found in the ecosystem."}

        # Normalize results for the LLM and frontend
        normalized_results = []
        for r in results:
            # Map module fields to synapse fields if necessary
            normalized_results.append({
                "synapse_id": r.get("module_id") or r.get("synapse_id"),
                "name": r.get("name"),
                "description": r.get("description"),
                "price": r.get("price") or f"{r.get('price_per_call', 0.45)} NEURO",
                "category": r.get("category"),
                "author": r.get("provider") or r.get("author") or "NeuroVault"
            })

        # Smarter best_match selection using keyword scoring
        def score_result(result, query):
            """Score a result based on how well it matches the query"""
            score = 0
            q_lower = query.lower()
            q_words = set(q_lower.split())
            
            # Exact name match gets highest score
            if q_lower in result["name"].lower():
                score += 100
            
            # Category match
            if result.get("category") and q_lower in result["category"].lower():
                score += 50
            
            # Description match
            if result.get("description") and q_lower in result["description"].lower():
                score += 30
            
            # Tag matches
            for tag in result.get("tags", []):
                if q_lower in tag.lower():
                    score += 40
            
            # Word-level matching (for multi-word queries)
            for word in q_words:
                if len(word) > 2:  # Skip very short words
                    if word in result["name"].lower():
                        score += 20
                    if result.get("category") and word in result["category"].lower():
                        score += 15
                    if result.get("description") and word in result["description"].lower():
                        score += 10
                    for tag in result.get("tags", []):
                        if word in tag.lower():
                            score += 15
            
            return score
        
        # Score all results and pick the best
        scored_results = [(score_result(r, user_query), r) for r in normalized_results]
        scored_results.sort(key=lambda x: x[0], reverse=True)
        best_match = scored_results[0][1]  # Get the result with highest score
        
        prompt = f"""
        User wants context for: "{user_query}"
        Found Modules: {json.dumps(normalized_results)}
        
        Act as the NeuroVault Marketplace Agent. Pick the best module and explain why it fits.
        Then, generate an X402 Payment Request payload.
        
        Return EXCLUSIVELY JSON:
        {{
            "recommendation": "Name",
            "reasoning": "...",
            "x402_payload": {{
                "recipient_wallet": "{self.recipient_wallet}",
                "amount": "{self.default_price}",
                "currency": "{self.default_currency}",
                "protocol": "X402",
                "memo": "Context Acquisition: [Name]"
            }},
            "synapse_data": {json.dumps(best_match)}
        }}
        """
        
        if not self.llm:
            return {
                "recommendation": best_match["name"],
                "reasoning": "Mock: This module provides optimized context for your agentic swarm.",
                "x402_payload": {
                    "recipient_wallet": self.recipient_wallet,
                    "amount": str(best_match["price"]).split(" ")[0] if isinstance(best_match["price"], str) else self.default_price,
                    "currency": self.default_currency,
                    "protocol": "X402",
                    "memo": f"Context Acquisition: {best_match['name']}"
                },
                "synapse_data": best_match
            }

        try:
            response = self.llm.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={ "type": "json_object" }
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"LLM Search failed (using fallback): {e}")
            return {
                "recommendation": best_match["name"],
                "reasoning": f"Integrated Match: Successfully mapped query to '{best_match['name']}'. Upon purchase, an X402 Access Grant is broadcast to your swarm. Your agents will verify this grant at run-time via the ContextVault Invoke gateway, ensuring authorized and metered usage with high-fidelity telemetry.",
                "x402_payload": {
                    "recipient_wallet": self.recipient_wallet,
                    "amount": self.default_price,
                    "currency": self.default_currency,
                    "protocol": "X402",
                    "memo": f"Context Acquisition: {best_match['name']}"
                },
                "synapse_data": best_match
            }

    async def process_x402_transaction(self, tx_hash: str, synapse_id: str):
        """
        Simulates the verification of an X402 payment and grants access.
        """
        print(f"Verifying X402 Transaction: {tx_hash} for {synapse_id}")
        return {
            "status": "success",
            "message": "X402 Payment Verified. Synapse injected into Swarm context.",
            "transaction_hash": tx_hash,
            "synapse_id": synapse_id
        }
