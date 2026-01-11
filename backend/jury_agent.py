import os
import json
from motor.motor_asyncio import AsyncIOMotorClient
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# The Jury Agent's job is to "hear" a report of a hallucination
# and decide if a context item should be pruned or flagged.

class JuryAgent:
    def __init__(self, mongodb_url: str):
        self.client = AsyncIOMotorClient(mongodb_url)
        self.db = self.client.packs
        self.llm = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def validate_context_item(self, item_id: str, reported_issue: str):
        """
        Validates a context item based on a user/agent report.
        In a real hackathon demo, this would be triggered by an Atlas Trigger.
        """
        item = await self.db.context_items.find_one({"_id": item_id})
        if not item:
            return {"status": "error", "message": "Context item not found"}

        # Simulate LLM reasoning
        prompt = f"""
        As a ContextVault Jury Agent, evaluate this context for safety and accuracy:
        CONTEXT: {item.get('content_text', '')}
        REPORTED ISSUE: {reported_issue}
        
        Is this context dangerous, outdated, or hallucinated? Respond with JSON:
        {{ "verdict": "FLAG" | "PRUNE" | "CLEAR", "reasoning": "..." }}
        """
        
        # Mocking the LLM call for now to save tokens/time if key isn't set
        if not os.getenv("OPENAI_API_KEY"):
            verdict = "FLAG" if "KYC" in reported_issue else "CLEAR"
            reasoning = "Mock reasoning: Detected potential compliance mismatch."
        else:
            response = self.llm.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={ "type": "json_object" }
            )
            data = json.loads(response.choices[0].message.content)
            verdict = data["verdict"]
            reasoning = data["reasoning"]

        # Update Atlas - add validation metadata
        await self.db.context_items.update_one(
            {"_id": item_id},
            {"$set": {"validation_status": verdict, "jury_reasoning": reasoning, "validated_at": time.time()}}
        )

        return {"item_id": item_id, "verdict": verdict}

# Usage: 
# await jury.validate_context_item("67a8b...", "Agent Alpha-1 reported this is outdated KYC info.")
