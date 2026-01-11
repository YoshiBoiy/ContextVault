"""Compliance Context Service - External service on port 8001"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import httpx
import os

app = FastAPI(title="Compliance Context Service")

# Backend URL - must be set in environment variables
BACKEND_URL = os.getenv("BACKEND_URL")
if not BACKEND_URL:
    print("WARNING: BACKEND_URL is not set. Please configure it in .env")


class ApplyRequest(BaseModel):
    input: str
    grant_id: str
    context: Optional[dict] = None


class ApplyResponse(BaseModel):
    output: str
    applied_constraints: list
    status: str = "success"


@app.post("/apply", response_model=ApplyResponse)
async def apply_compliance(request: ApplyRequest):
    """Apply compliance constraints to input text"""
    # Validate grant by calling backend (if grant_id provided)
    if request.grant_id:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                grant_status = await client.get(
                    f"{BACKEND_URL}/api/grants/{request.grant_id}/status"
                )
                
                if grant_status.status_code != 200:
                    raise HTTPException(status_code=403, detail="Invalid or expired grant")
                
                grant_data = grant_status.json()
                if grant_data.get("status") != "active":
                    raise HTTPException(status_code=403, detail=f"Grant status: {grant_data.get('status')}")
        except httpx.RequestError:
            # If backend is unreachable, continue anyway for demo purposes
            pass
    
    # Apply compliance transformations
    input_text = request.input
    
    # Compliance rules for fintech board-safe language
    compliance_rules = [
        ("speculative", "carefully considered"),
        ("guaranteed returns", "potential returns"),
        ("no risk", "measured risk"),
        ("guaranteed profit", "potential for returns"),
        ("sure thing", "potential opportunity"),
        ("invest now", "consider carefully"),
    ]
    
    output = input_text
    applied_constraints = []
    
    for old_phrase, new_phrase in compliance_rules:
        if old_phrase.lower() in output.lower():
            output = output.replace(old_phrase, new_phrase)
            output = output.replace(old_phrase.capitalize(), new_phrase.capitalize())
            applied_constraints.append(f"Replaced '{old_phrase}' with '{new_phrase}'")
    
    # Add compliance disclaimer if it's about financial products
    if any(keyword in output.lower() for keyword in ["stablecoin", "crypto", "blockchain", "investment"]):
        disclaimer = "\n\n[Compliance Notice: This content has been reviewed for board-safe language. All statements are informational and do not constitute financial advice.]"
        if disclaimer not in output:
            output += disclaimer
            applied_constraints.append("Added compliance disclaimer")
    
    return ApplyResponse(
        output=output,
        applied_constraints=applied_constraints,
        status="success"
    )


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "compliance-context-service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

