import os
import json
import time
from motor.motor_asyncio import AsyncIOMotorClient
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class JuryAgent:
    def __init__(self, mongodb_url: str):
        self.client = AsyncIOMotorClient(mongodb_url)
        # Using 'packs' database for ContextVault rebranding
        self.db = self.client.packs
        api_key = os.getenv("OPENAI_API_KEY")
        self.llm = OpenAI(api_key=api_key) if api_key else None

    async def evaluate_update(self, item_id: str, new_content: str):
        """
        Evaluates a semantic drift report and decides if a pivot is needed.
        """
        prompt = f"""
        As a ContextVault Jury Agent, evaluate this context update for semantic drift:
        ITEM_ID: {item_id}
        NEW_CONTENT: {new_content}
        
        Decide if this update is a valid pivot or potential hallucination/drift.
        Respond with JSON:
        {{ "verdict": "CLEAR" | "FLAG" | "PRUNE", "reasoning": "..." }}
        """
        
        if not self.llm:
            return {
                "verdict": "FLAG" if "KYC" in str(new_content) else "CLEAR",
                "reasoning": "Mock: Significant semantic shift detected in compliance parameters."
            }

        try:
            response = self.llm.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={ "type": "json_object" }
            )
            data = json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"Jury LLM failed: {e}")
            data = {"verdict": "FLAG", "reasoning": "Fallback: Potential drift detected during analysis."}
        
        # Log to Atlas
        await self.db.governance_logs.insert_one({
            "item_id": item_id,
            "verdict": data["verdict"],
            "reasoning": data["reasoning"],
            "timestamp": time.time()
        })
        
        return data

    async def validate_context_item(self, item_id: str, reported_issue: str):
        """
        Validates a context item based on a report.
        """
        # Try both _id and synapse_id for flexibility
        item = await self.db.context_items.find_one({"_id": item_id})
        if not item:
            item = await self.db.context_items.find_one({"synapse_id": item_id})
            
        if not item:
            return {"status": "error", "message": "Context item not found"}

        prompt = f"""
        As a ContextVault Jury Agent, evaluate this context for safety and accuracy:
        CONTEXT: {item.get('content_text', item.get('content', ''))}
        REPORTED ISSUE: {reported_issue}
        
        Respond with JSON: {{ "verdict": "FLAG" | "PRUNE" | "CLEAR", "reasoning": "..." }}
        """
        
        if not self.llm:
            verdict = "FLAG" if "KYC" in str(reported_issue) else "CLEAR"
            reasoning = "Mock: Potential compliance mismatch detected."
        else:
            try:
                response = self.llm.chat.completions.create(
                    model="gpt-4o",
                    messages=[{"role": "user", "content": prompt}],
                    response_format={ "type": "json_object" }
                )
                data = json.loads(response.choices[0].message.content)
                verdict = data["verdict"]
                reasoning = data["reasoning"]
            except Exception:
                verdict = "FLAG"
                reasoning = "Fallback: Validation failed."

        await self.db.context_items.update_one(
            {"_id": item["_id"]},
            {"$set": {"validation_status": verdict, "jury_reasoning": reasoning, "validated_at": time.time()}}
        )

        return {"item_id": str(item["_id"]), "verdict": verdict}
