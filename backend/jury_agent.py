import os
import json
from motor.motor_asyncio import AsyncIOMotorClient
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# The Jury Agent's job is to "hear" a report of a hallucination
# and decide if a Synapse should be pruned or flagged.

class JuryAgent:
    def __init__(self, mongodb_url: str):
        self.client = AsyncIOMotorClient(mongodb_url)
        self.db = self.client.neurovault
        self.llm = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def validate_synapse(self, synapse_id: str, reported_issue: str):
        """
        Validates a Synapse based on a user/agent report.
        In a real hackathon demo, this would be triggered by an Atlas Trigger.
        """
        synapse = await self.db.synapses.find_one({"_id": synapse_id})
        if not synapse:
            return {"status": "error", "message": "Synapse not found"}

        # Simulate LLM reasoning
        prompt = f"""
        As a NeuroVault Jury Agent, evaluate this context for safety and accuracy:
        CONTEXT: {synapse['content']}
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

        # Update Atlas
        await self.db.synapses.update_one(
            {"_id": synapse_id},
            {"$set": {"status": verdict, "jury_reasoning": reasoning}}
        )

        return {"synapse_id": synapse_id, "verdict": verdict}

# Usage: 
# await jury.validate_synapse("67a8b...", "Agent Alpha-1 reported this is outdated KYC info.")
